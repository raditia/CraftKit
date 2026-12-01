const crypto = require('crypto');
const { decide } = require('./context-eligibility');

const withheld = reason => ({ status: 'withheld', reason });

// The host pins operator identity/key and current revocations outside receipt metadata.
// A signature proves key possession, not human presence or source correctness.
function decideSigned(reference, trusted, receipt, operator) {
  if (!operator || operator.state !== 'active' || typeof operator.owner !== 'string' ||
      !operator.owner || !(operator.publicKey instanceof crypto.KeyObject) ||
      operator.publicKey.type !== 'public' || operator.publicKey.asymmetricKeyType !== 'ed25519' ||
      typeof operator.repository !== 'string' || !operator.repository ||
      typeof operator.worktree !== 'string' || !operator.worktree ||
      !(operator.feature === null || typeof operator.feature === 'string' && operator.feature.length > 0)) {
    return withheld('operator-unavailable');
  }
  if (!trusted || !Number.isSafeInteger(trusted.now) || !Array.isArray(trusted.revokedApprovals) ||
      !trusted.revokedApprovals.every(id => typeof id === 'string' && id.length > 0)) {
    return withheld('approval-state-unavailable');
  }
  if (operator.repository !== trusted.repository || operator.worktree !== trusted.worktree ||
      operator.feature !== null && operator.feature !== trusted.feature) return withheld('operator-scope');
  if (!receipt || typeof receipt.payload !== 'string' || Buffer.byteLength(receipt.payload) > 8192 ||
      typeof receipt.signature !== 'string' || receipt.signature.length !== 88) {
    return withheld('invalid-receipt');
  }

  try {
    const signature = Buffer.from(receipt.signature, 'base64');
    if (signature.length !== 64 || signature.toString('base64') !== receipt.signature ||
        !crypto.verify(null, Buffer.from(receipt.payload), operator.publicKey, signature)) {
      return withheld('invalid-signature');
    }
    const payload = JSON.parse(receipt.payload);
    if (!payload || JSON.stringify(payload) !== receipt.payload ||
        Object.keys(payload).sort().join(',') !== 'grant,id,issuedAt,purpose,version' ||
        payload.version !== 1 || payload.purpose !== 'craftkit.context-read.v1' ||
        typeof payload.id !== 'string' || !payload.id ||
        !Number.isSafeInteger(payload.issuedAt) || payload.issuedAt < 0 || payload.issuedAt > trusted.now ||
        !payload.grant || !Number.isSafeInteger(payload.grant.expiresAt) ||
        payload.grant.expiresAt <= payload.issuedAt || payload.grant.expiresAt <= trusted.now ||
        !payload.grant.reference || payload.grant.reference.owner !== operator.owner) {
      return withheld('invalid-approval');
    }
    if (trusted.revokedApprovals.includes(payload.id)) return withheld('approval-revoked');
    return decide(reference, { ...trusted, grants: [payload.grant] });
  } catch (_) { return withheld('invalid-receipt'); }
}

module.exports = { decideSigned };
