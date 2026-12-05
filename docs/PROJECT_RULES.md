# Project rules

1. Keep UI, API transport, business logic, crypto and persistence separate.
2. Never commit `.env`, keys, tokens or real sensor data.
3. Never log keys or sensitive plaintext.
4. Do not silently downgrade or substitute algorithms.
5. Verify SP 800-232 test vectors before claiming standards compliance.
6. Authenticate before releasing plaintext.
7. Enforce nonce uniqueness per key and add replay protection.
8. Validate external inputs; return safe error messages.
9. Every feature requires tests and documentation.
10. Make small changes, run tests, review diffs before committing.
11. Do not make benchmark claims without reproducible measurements.
12. Hardware encryption must occur on the ESP32 before transmission.
