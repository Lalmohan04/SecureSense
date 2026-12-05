# Cryptographic Implementation Notes

## Current status

The project includes an **Ascon-AEAD128 adapter** (src/securesense/crypto/ascon_adapter.py) backed by a reference implementation (_ascon_reference.py) for the research prototype flow.

This enables:
- authenticated encryption/decryption in the API simulation pipeline
- tamper-detection tests (invalid tag/ciphertext/associated data)
- local software micro-benchmarks

## Important caveats (read before making claims)

- **Do not claim production readiness.** This is a research prototype.
- **Standards compliance claim gate:** before claiming finalized **NIST SP 800-232 Ascon-AEAD128** compliance, verify the exact implementation against official NIST SP 800-232 test vectors and document the source/version.
- **Reference vs. optimized:** a reference implementation is suitable for correctness/testing, not for performance claims on embedded hardware.
- **Nonce uniqueness is mandatory:** never reuse a nonce with the same key.
- **Authenticate before releasing plaintext:** the decrypt path must fail closed on authentication errors.

## Verification checklist

- [x] Project adapter exposes encrypt/decrypt interface for Ascon-AEAD128
- [x] Unit/integration tests cover round-trip and tamper/replay rejection paths
- [x] KAT/reference check script exists (scripts/check_ascon_kat.py)
- [ ] Confirm official NIST SP 800-232 test vectors for the exact implementation/version used
- [ ] Document nonce-generation strategy for real devices (monotonic/counter-based per key)
- [ ] Document key provisioning/rotation plan for hardware deployment

## Operational rules

- Configure keys via environment (ASCON_KEY_HEX), never in source control.
- Use a fresh nonce for every encryption under the same key.
- Bind metadata (protocol version, device ID, sequence) as associated data.
- Reject packets on authentication failure, invalid payload, or replay.

## Next crypto milestones

1. Run and document official SP 800-232 vector verification for the selected implementation.
2. Add AES-GCM comparison backend (same interface) for benchmarking.
3. Define embedded-safe nonce/counter scheme for ESP32 firmware.
4. Add persistent replay-state storage for multi-process deployment.
