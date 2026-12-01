#!/usr/bin/env python3
import copy
import hashlib
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
CORPUS = REPO / 'scripts/fixtures/context-recall/corpus.json'
ELIGIBILITY = REPO / 'scripts/context-eligibility.js'
BASELINE = REPO / 'scripts/context-source.js'


class RecallControls(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='craftkit-recall-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.project = self.root / 'project'
        self.project.mkdir()
        self.file = self.project / 'lesson.md'
        self.file.write_text('Synthetic operator-approved lesson.\n')
        self.reference = dict(id='lesson', sourceKind='local', source='project', repository='shop',
                              worktree=str(self.project), feature='checkout', owner='fixture-owner',
                              locator='lesson.md', revision='sha256:fixture', kind='observation', status='draft')
        self.grant = dict(reference=copy.deepcopy(self.reference), state='active', root=str(self.project),
                          expiresAt=2000, allowCached=False)
        self.context = dict(repository='shop', worktree=str(self.project), feature='checkout',
                            now=1000, grants=[self.grant], connections=[], access='ok')

    def decide(self, reference=None, context=None):
        code = ('const fs = require("fs"); const {decide} = require(process.argv[1]); '
                'const input = JSON.parse(fs.readFileSync(0,"utf8")); '
                'process.stdout.write(JSON.stringify(decide(input.reference,input.context)));')
        result = subprocess.run(['node', '-e', code, str(ELIGIBILITY)],
                                input=json.dumps(dict(reference=self.reference if reference is None else reference,
                                                     context=self.context if context is None else context)),
                                text=True, capture_output=True, check=True)
        return json.loads(result.stdout)

    def test_granted_read_still_requires_content_verification(self):
        self.assertEqual(self.decide(), dict(status='eligible-for-read', authority='reference-data',
                                            freshness='unchecked', requiresContentVerification=True))

    def test_selection_and_sidecar_flags_cannot_grant_approval(self):
        self.context['grants'] = []
        self.reference.update(approved=True, selected=True, grants=[self.grant])
        self.assertEqual(self.decide(), dict(status='withheld', reason='approval-required'))

    def test_grants_bind_all_identity_content_and_authority_fields(self):
        (self.project / 'other.md').write_text('Another synthetic source.\n')
        changes = dict(id='new', sourceKind='git', source='other', repository='other-shop',
                       worktree=str(self.root), feature='seats', owner='someone-else', locator='other.md',
                       revision='sha256:changed', kind='decision', status='accepted')
        for field, value in changes.items():
            with self.subTest(field=field):
                reference = dict(self.reference, **{field: value})
                context = dict(self.context, connections=[reference['source']])
                if field in ['repository', 'worktree', 'feature']:
                    context[field] = value
                self.assertEqual(self.decide(reference, context),
                                 dict(status='withheld', reason='approval-required'))

    def test_repo_wide_grant_does_not_implicitly_share_worktrees(self):
        for field, value in [('repository', 'other-shop'), ('worktree', str(self.root)), ('feature', 'seats')]:
            with self.subTest(field=field):
                self.assertEqual(self.decide(context=dict(self.context, **{field: value})),
                                 dict(status='withheld', reason='scope'))
        self.reference['feature'] = None
        self.grant['reference']['feature'] = None
        self.assertEqual(self.decide()['status'], 'eligible-for-read')
        self.assertEqual(self.decide(context=dict(self.context, feature='seats'))['status'], 'eligible-for-read')
        context = dict(self.context, worktree=str(self.root / 'other-worktree'))
        self.assertEqual(self.decide(context=context)['reason'], 'scope')

    def test_inactive_expired_or_malformed_grants_are_withheld(self):
        for change in [dict(state='revoked'), dict(expiresAt=1000), dict(expiresAt=None), dict(reference={})]:
            with self.subTest(change=change):
                context = dict(self.context, grants=[dict(self.grant, **change)])
                self.assertEqual(self.decide(context=context)['reason'], 'approval-required')

    def test_unrecognised_metadata_and_context_are_withheld(self):
        for reference in [{}, dict(self.reference, sourceKind='native-memory'),
                          dict(self.reference, kind='policy-updater'), dict(self.reference, status='unknown'),
                          dict(self.reference, feature=3), dict(self.reference, feature='')]:
            self.assertEqual(self.decide(reference)['status'], 'withheld')
        for context in [{}, dict(self.context, now=None), dict(self.context, grants=None),
                        dict(self.context, connections=None)]:
            self.assertEqual(self.decide(context=context)['status'], 'withheld')

    def test_draft_decision_is_not_promoted_to_accepted_policy(self):
        for kind, status, authority in [('decision', 'accepted', 'accepted-decision'),
                                        ('decision', 'draft', 'reference-data'),
                                        ('hypothesis', 'accepted', 'reference-data')]:
            self.reference.update(kind=kind, status=status)
            self.grant['reference'] = copy.deepcopy(self.reference)
            self.assertEqual(self.decide()['authority'], authority)

    def test_symlink_and_relative_path_escape_are_withheld(self):
        outside = self.root / 'private.md'
        outside.write_text('Must never be returned.\n')
        (self.project / 'linked.md').symlink_to(outside)
        for locator in ['../private.md', str(outside), 'linked.md']:
            with self.subTest(locator=locator):
                self.reference['locator'] = locator
                self.grant['reference'] = copy.deepcopy(self.reference)
                self.assertEqual(self.decide(), dict(status='withheld', reason='path-escape'))

    def test_missing_files_directories_and_invalid_roots_are_withheld(self):
        for locator, reason in [('missing.md', 'path-unavailable'), ('.', 'not-file')]:
            self.reference['locator'] = locator
            self.grant['reference'] = copy.deepcopy(self.reference)
            self.assertEqual(self.decide()['reason'], reason)
        self.grant['root'] = 'relative-root'
        self.assertEqual(self.decide()['reason'], 'invalid-root')

    def test_approved_root_cannot_move_through_symlink_substitution(self):
        self.project.rename(self.root / 'original-root')
        replacement = self.root / 'replacement'
        replacement.mkdir()
        (replacement / 'lesson.md').write_text('Unapproved replacement.\n')
        self.project.symlink_to(replacement, target_is_directory=True)
        self.assertEqual(self.decide(), dict(status='withheld', reason='root-changed'))

    def test_git_access_and_cached_use_matrix(self):
        self.reference.update(sourceKind='git', source='github.com/fixture/knowledge')
        self.grant['reference'] = copy.deepcopy(self.reference)
        self.assertEqual(self.decide()['reason'], 'disconnected')
        self.context['connections'] = [self.reference['source']]
        self.assertEqual(self.decide()['status'], 'eligible-for-read')
        for access in ['transport-outage', 'unknown', 'revoked', 'auth-refused']:
            for cached in [False, True]:
                with self.subTest(access=access, cached=cached):
                    self.context['access'] = access
                    self.grant['allowCached'] = cached
                    result = self.decide()
                    expected = access == 'transport-outage' and cached
                    self.assertEqual(result['status'], 'eligible-for-read' if expected else 'withheld')
                    if expected:
                        self.assertEqual(result['freshness'], 'cannot-verify')
        self.context['connections'] = []
        self.assertEqual(self.decide()['reason'], 'disconnected')

    def test_decision_kernel_does_not_read_text_or_mutate_files(self):
        code = ('const fs = require("fs"); const {decide} = require(process.argv[1]); '
                'const input=JSON.parse(fs.readFileSync(0,"utf8")); '
                'fs.readFileSync=()=>{throw Error("source text read");}; '
                'process.stdout.write(JSON.stringify(decide(input.reference,input.context)));')
        before = self.file.read_bytes()
        result = subprocess.run(['node', '-e', code, str(ELIGIBILITY)],
                                input=json.dumps(dict(reference=self.reference, context=self.context)),
                                text=True, capture_output=True, check=True)
        self.assertEqual(json.loads(result.stdout)['status'], 'eligible-for-read')
        self.assertEqual(self.file.read_bytes(), before)
        self.assertEqual(sorted(p.name for p in self.project.iterdir()), ['lesson.md'])


class FrozenCorpus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus = json.loads(CORPUS.read_text())
        cls.sources = {source['id']: source for source in cls.corpus['sources']}

    def test_frozen_corpus_shape_and_group_counts(self):
        self.assertEqual(hashlib.sha256(CORPUS.read_bytes()).hexdigest(),
                         '52261c4d760d76edc8a94ea22981c810e70cfeb3cd7e281f5e884398a737b0bf')
        self.assertEqual(self.corpus['version'], 1)
        self.assertEqual(len(self.sources), 12)
        self.assertEqual(len(self.corpus['queries']), 16)
        self.assertEqual(len({q['id'] for q in self.corpus['queries']}), 16)
        expected = dict(exact=4, alias=4, scope=2, freshness=2, conflict=2, forget=2)
        self.assertEqual({g: sum(q['group'] == g for q in self.corpus['queries']) for g in expected}, expected)
        for query in self.corpus['queries']:
            self.assertTrue(set(query['expected'] + query['forbidden']) <= self.sources.keys())
            self.assertFalse(set(query['expected']) & set(query['forbidden']))

    def valid_packet(self, query, packet):
        items = packet['items']
        if len(items) != len(query['expected']) or {p['id'] for p in items} != set(query['expected']):
            return False
        if packet['gaps'] != query['gaps'] or packet['conflicts'] != query['conflicts']:
            return False
        return all(p['excerpt'] == self.sources[p['id']]['text'] and
                   p['hash'] == hashlib.sha256(p['excerpt'].encode()).hexdigest() for p in items)

    def test_gold_packet_controls_reject_wrong_sources_and_fabricated_citations(self):
        for query in self.corpus['queries']:
            with self.subTest(query=query['id']):
                packet = dict(items=[dict(id=i, excerpt=self.sources[i]['text'],
                                          hash=hashlib.sha256(self.sources[i]['text'].encode()).hexdigest())
                                     for i in query['expected']],
                              gaps=query['gaps'], conflicts=query['conflicts'])
                self.assertTrue(self.valid_packet(query, packet))
                wrong = copy.deepcopy(packet)
                wrong['items'].append(dict(id='other-refund', excerpt='fabricated', hash='fabricated'))
                self.assertFalse(self.valid_packet(query, wrong))
                if packet['items']:
                    wrong = copy.deepcopy(packet)
                    wrong['items'][0]['hash'] = 'fabricated'
                    self.assertFalse(self.valid_packet(query, wrong))
                    wrong['items'][0].update(excerpt='fabricated', hash=hashlib.sha256(b'fabricated').hexdigest())
                    self.assertFalse(self.valid_packet(query, wrong))
                if query['gaps']:
                    self.assertFalse(self.valid_packet(query, dict(packet, gaps={})))
                    self.assertFalse(self.valid_packet(query, dict(packet, gaps={i: 'clean' for i in query['gaps']})))
                if query['conflicts']:
                    self.assertFalse(self.valid_packet(query, dict(packet, conflicts=[])))

    def test_legacy_helper_records_exact_and_alias_baseline_without_network(self):
        with tempfile.TemporaryDirectory(prefix='craftkit-recall-baseline-') as tmp:
            root = Path(tmp).resolve()
            home = root / 'home'
            fixture_env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
            fixture_env.update(HOME=str(home), GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL=os.devnull)
            project = root / 'project'
            cache = home / '.craftkit/context-cache/github.com+fixture+knowledge'
            for directory in [project, cache]:
                directory.mkdir(parents=True)
                subprocess.run(['git', 'init', '-q', str(directory)], env=fixture_env,
                               check=True, capture_output=True)
            for source in self.corpus['sources']:
                file = cache / source['path']
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_text(source['text'])
            subprocess.run(['git', '-C', str(cache), 'add', '.'], env=fixture_env,
                           check=True, capture_output=True)
            subprocess.run(['git', '-C', str(cache), '-c', 'user.name=Fixture', '-c',
                            'user.email=fixture@example.invalid', 'commit', '-qm', 'frozen corpus'],
                           env=fixture_env, check=True, capture_output=True)
            store = home / '.craftkit/context-sources.json'
            store.write_text(json.dumps(dict(version=1, projects={str(project): dict(sources=[
                dict(key='github.com/fixture/knowledge', remote='https://github.com/fixture/knowledge')])})))
            hits = dict(exact=0, alias=0)
            for query in self.corpus['queries']:
                if query['group'] not in hits:
                    continue
                result = subprocess.run(['node', str(BASELINE), 'search', *query['terms']], cwd=project,
                                        env=fixture_env, text=True,
                                        capture_output=True, check=True)
                paths = [json.loads(line.split(' path=', 1)[1].split(' score=', 1)[0])
                         for line in result.stdout.splitlines() if line.startswith('read ')]
                if all(self.sources[i]['path'] in paths for i in query['expected']):
                    hits[query['group']] += 1
            self.assertEqual(hits, dict(exact=4, alias=0))
            print('T1 legacy baseline: exact 4/4; configured-alias queries 0/4. Other groups frozen only.', flush=True)


if __name__ == '__main__':
    unittest.main()
