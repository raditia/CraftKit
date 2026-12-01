const fs = require('fs');
const path = require('path');

const BINDING = ['id', 'sourceKind', 'source', 'repository', 'worktree', 'feature',
  'owner', 'locator', 'revision', 'kind', 'status'];
const withheld = reason => ({ status: 'withheld', reason });

// The caller must authenticate grants independently of reference metadata.
// This decision kernel has no host approval channel and reads no source text.
function decide(reference, trusted) {
  if (!reference || !trusted || !Array.isArray(trusted.grants) ||
      !Array.isArray(trusted.connections) || !Number.isFinite(trusted.now) ||
      !BINDING.every(k => (k === 'feature' && reference[k] === null) ||
        typeof reference[k] === 'string' && reference[k].length > 0) ||
      !['local', 'git'].includes(reference.sourceKind) ||
      !['decision', 'requirement', 'observation', 'hypothesis'].includes(reference.kind) ||
      !['accepted', 'draft'].includes(reference.status)) return withheld('invalid-metadata');

  if (reference.repository !== trusted.repository || reference.worktree !== trusted.worktree ||
      (reference.feature !== null && reference.feature !== trusted.feature)) return withheld('scope');

  const grant = trusted.grants.find(g => g && g.state === 'active' && g.reference &&
    Number.isFinite(g.expiresAt) && g.expiresAt > trusted.now &&
    BINDING.every(k => g.reference[k] === reference[k]));
  if (!grant) return withheld('approval-required');

  if (reference.sourceKind === 'git') {
    if (!trusted.connections.includes(reference.source)) return withheld('disconnected');
    if (trusted.access !== 'ok' &&
        !(trusted.access === 'transport-outage' && grant.allowCached === true)) {
      return withheld('access-unverified');
    }
  }

  if (typeof grant.root !== 'string' || !path.isAbsolute(grant.root)) return withheld('invalid-root');
  try {
    const root = fs.realpathSync(grant.root);
    if (root !== grant.root) return withheld('root-changed');
    const target = fs.realpathSync(path.resolve(root, reference.locator));
    const relative = path.relative(root, target);
    if (relative === '..' || relative.startsWith('..' + path.sep) || path.isAbsolute(relative)) {
      return withheld('path-escape');
    }
    if (!fs.statSync(target).isFile()) return withheld('not-file');
  } catch (_) { return withheld('path-unavailable'); }

  return {
    status: 'eligible-for-read',
    authority: reference.status === 'accepted' && reference.kind === 'decision'
      ? 'accepted-decision' : 'reference-data',
    freshness: reference.sourceKind === 'git' && trusted.access === 'transport-outage'
      ? 'cannot-verify' : 'unchecked',
    requiresContentVerification: true,
  };
}

module.exports = { decide };
