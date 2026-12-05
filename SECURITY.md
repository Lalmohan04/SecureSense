# Security Policy

## Project status

SecureSense is a **research prototype**, not production-hardened software. It demonstrates an authenticated-encryption workflow for IoT-style sensor messages, but it should not be treated as a drop-in production security solution.

## Reporting a vulnerability

If you discover a security issue, please **do not open a public issue with exploit details**.

Instead, report it privately to the maintainer (for this repo: https://github.com/Lalmohan04). Include:

- A clear description of the issue and impact
- Steps to reproduce / proof of concept
- Affected files/components and commit/version
- Any suggested mitigation (optional)

We will review and address valid reports as appropriate for a prototype project.

## Security guidelines for contributors

- **No secrets in git:** never commit `.env`, keys, tokens, or real device data.
- **No sensitive logging:** do not log keys, plaintext payloads, or raw secret material.
- **Authenticate before use:** only release/accept plaintext after successful AEAD verification.
- **Bind metadata:** authenticate protocol version, device ID, and sequence as associated data.
- **Nonce discipline:** never reuse a nonce with the same key.
- **Replay protection:** enforce freshness/sequence checks; persist state for real deployments.
- **Input validation:** validate decrypted payloads and return safe error messages.
- **Honest crypto claims:** do not claim NIST SP 800-232 compliance without a vetted implementation and passing official test vectors.
- **End-to-end protection:** in hardware mode, encrypt on the ESP32 before transmission (server-side encryption after plaintext receipt is not end-to-end).
