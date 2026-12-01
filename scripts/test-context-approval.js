const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { test } = require('node:test');
const { decideSigned } = require('./context-approval');

function fixture(t) {
  const root = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'craftkit-approval-')));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  fs.writeFileSync(path.join(root, 'lesson.md'), 'Synthetic signed lesson.\n');
  const keys = crypto.generateKeyPairSync('ed25519');
  const reference = { id: 'lesson', sourceKind: 'local', source: 'project', repository: 'shop',
    worktree: root, feature: 'checkout', owner: 'fixture-owner', locator: 'lesson.md',
    revision: 'sha256:fixture', kind: 'observation', status: 'draft' };
  const payload = { version: 1, purpose: 'craftkit.context-read.v1', id: 'approval-1', issuedAt: 1000,
    grant: { reference: { ...reference }, state: 'active', root, expiresAt: 2000, allowCached: false } };
  const trusted = { repository: 'shop', worktree: root, feature: 'checkout', now: 1500,
    connections: [], access: 'ok', grants: [], revokedApprovals: [] };
  const operator = { owner: 'fixture-owner', state: 'active', publicKey: keys.publicKey,
    repository: 'shop', worktree: root, feature: 'checkout' };
  const sign = (value = payload) => {
    const text = typeof value === 'string' ? value : JSON.stringify(value);
    return { payload: text, signature: crypto.sign(null, Buffer.from(text), keys.privateKey).toString('base64') };
  };
  return { root, reference, payload, trusted, operator, sign, keys };
}

test('signed read grant remains scoped and requires content verification', t => {
  const f = fixture(t);
  const result = decideSigned(f.reference, f.trusted, f.sign(), f.operator);
  assert.equal(result.status, 'eligible-for-read');
  assert.equal(result.requiresContentVerification, true);
  assert.equal(result.freshness, 'unchecked');
  assert.deepEqual(fs.readdirSync(f.root), ['lesson.md']);
});

test('consumer subprocess receives only public key and signed grant', t => {
  const f = fixture(t);
  const publicKey = f.keys.publicKey.export({ type: 'spki', format: 'pem' });
  const input = JSON.stringify({ reference: f.reference, trusted: f.trusted, receipt: f.sign() });
  assert.equal(input.includes('PRIVATE KEY'), false);
  const code = 'const fs=require("fs"),crypto=require("crypto");' +
    'const {decideSigned}=require(process.argv[1]); const i=JSON.parse(fs.readFileSync(0,"utf8"));' +
    'const operator={owner:"fixture-owner",state:"active",repository:"shop",feature:"checkout",worktree:' +
    JSON.stringify(f.root) + ',publicKey:crypto.createPublicKey(' + JSON.stringify(publicKey) + ')};' +
    'process.stdout.write(JSON.stringify(decideSigned(i.reference,i.trusted,i.receipt,operator)));';
  const child = spawnSync(process.execPath, ['-e', code, path.join(__dirname, 'context-approval.js')],
    { input, encoding: 'utf8', timeout: 5000 });
  assert.equal(child.status, 0, child.stderr);
  assert.equal(JSON.parse(child.stdout).status, 'eligible-for-read');
});

test('receipt cannot substitute its own trust anchor', t => {
  const f = fixture(t);
  const attacker = crypto.generateKeyPairSync('ed25519');
  const receipt = f.sign();
  receipt.signature = crypto.sign(null, Buffer.from(receipt.payload), attacker.privateKey).toString('base64');
  receipt.publicKey = attacker.publicKey.export({ type: 'spki', format: 'pem' });
  assert.equal(decideSigned(f.reference, f.trusted, receipt, f.operator).reason, 'invalid-signature');
});

test('tampering with signed target, root or cached-use permission fails', t => {
  const f = fixture(t);
  for (const mutate of [p => { p.grant.reference.locator = 'other.md'; },
    p => { p.grant.root = '/'; }, p => { p.grant.allowCached = true; }]) {
    const receipt = f.sign();
    const payload = JSON.parse(receipt.payload);
    mutate(payload);
    receipt.payload = JSON.stringify(payload);
    assert.equal(decideSigned(f.reference, f.trusted, receipt, f.operator).reason, 'invalid-signature');
  }
});

test('a valid signature cannot transfer approval to another binding or query scope', t => {
  const f = fixture(t);
  const receipt = f.sign();
  for (const change of [{ id: 'other' }, { revision: 'sha256:changed' }, { owner: 'other' },
    { locator: 'other.md' }, { kind: 'decision' }, { status: 'accepted' }]) {
    assert.equal(decideSigned({ ...f.reference, ...change }, f.trusted, receipt, f.operator).status, 'withheld');
  }
  for (const change of [{ repository: 'other' }, { worktree: '/' }, { feature: 'seats' }]) {
    assert.equal(decideSigned(f.reference, { ...f.trusted, ...change }, receipt, f.operator).reason, 'operator-scope');
  }
});

test('caller-supplied unsigned grants never bypass receipt verification', t => {
  const f = fixture(t);
  f.trusted.grants = [f.payload.grant];
  assert.equal(decideSigned(f.reference, f.trusted, null, f.operator).status, 'withheld');
  const receipt = f.sign();
  const changed = { ...f.reference, revision: 'sha256:unapproved-change' };
  f.trusted.grants = [{ ...f.payload.grant, reference: changed }];
  assert.equal(decideSigned(changed, f.trusted, receipt, f.operator).reason, 'approval-required');
});

test('pinned issuer cannot authorize another repository despite a valid signature', t => {
  const f = fixture(t);
  f.reference.repository = 'other-shop';
  f.payload.grant.reference.repository = 'other-shop';
  f.trusted.repository = 'other-shop';
  assert.equal(decideSigned(f.reference, f.trusted, f.sign(), f.operator).reason, 'operator-scope');
});

test('time, domain, owner and schema constraints apply even to correctly signed payloads', t => {
  const f = fixture(t);
  for (const mutate of [p => { p.issuedAt = 1600; }, p => { p.issuedAt = -1; },
    p => { p.grant.expiresAt = 1500; }, p => { p.grant.expiresAt = 999; },
    p => { p.purpose = 'craftkit.context-maintenance.v1'; }, p => { p.version = 2; },
    p => { p.grant.reference.owner = 'other-owner'; }, p => { p.id = ''; },
    p => { p.extra = true; }]) {
    const payload = structuredClone(f.payload);
    mutate(payload);
    assert.equal(decideSigned(f.reference, f.trusted, f.sign(payload), f.operator).status, 'withheld');
  }
});

test('duplicate-key and malformed JSON cannot acquire approval', t => {
  const f = fixture(t);
  for (const text of ['{', '{}', 'null', f.sign().payload.replace('"version":1', '"version":2,"version":1')]) {
    assert.equal(decideSigned(f.reference, f.trusted, f.sign(text), f.operator).status, 'withheld');
  }
});

test('revocation is checked independently of signed bytes', t => {
  const f = fixture(t);
  const receipt = f.sign();
  assert.equal(decideSigned(f.reference, { ...f.trusted, revokedApprovals: ['approval-1'] }, receipt, f.operator)
    .reason, 'approval-revoked');
  assert.equal(decideSigned(f.reference, f.trusted, receipt, { ...f.operator, state: 'revoked' })
    .reason, 'operator-unavailable');
  assert.equal(decideSigned(f.reference, { ...f.trusted, revokedApprovals: undefined }, receipt, f.operator)
    .reason, 'approval-state-unavailable');
});

test('bounded repeated reads are allowed without claiming one-time replay prevention', t => {
  const f = fixture(t);
  const receipt = f.sign();
  assert.equal(decideSigned(f.reference, f.trusted, receipt, f.operator).status, 'eligible-for-read');
  assert.equal(decideSigned(f.reference, f.trusted, receipt, f.operator).status, 'eligible-for-read');
  assert.equal(decideSigned(f.reference, { ...f.trusted, now: 2000 }, receipt, f.operator).status, 'withheld');
});

test('missing, private or wrong-algorithm trust anchors are unavailable', t => {
  const f = fixture(t);
  const wrong = crypto.generateKeyPairSync('ec', { namedCurve: 'prime256v1' });
  for (const operator of [null, {}, { ...f.operator, publicKey: f.keys.privateKey },
    { ...f.operator, publicKey: wrong.publicKey }, { ...f.operator, publicKey: 'self-declared' }]) {
    assert.equal(decideSigned(f.reference, f.trusted, f.sign(), operator).reason, 'operator-unavailable');
  }
});

test('malformed, oversized or noncanonical encodings fail closed', t => {
  const f = fixture(t);
  for (const receipt of [null, {}, { payload: 'x'.repeat(8193), signature: 'x'.repeat(88) },
    { ...f.sign(), signature: '*'.repeat(88) }, { ...f.sign(), signature: 'A'.repeat(88) },
    f.sign(JSON.stringify(f.payload, null, 2))]) {
    assert.equal(decideSigned(f.reference, f.trusted, receipt, f.operator).status, 'withheld');
  }
});
