# Architecture

- `apps/api`: HTTP transport, validation and HTTP error mapping.
- `apps/dashboard`: presentation only; no cryptographic business logic.
- `src/securesense/crypto`: AEAD abstraction and algorithm-specific adapter.
- `src/securesense/services`: application use cases.
- `src/securesense/domain`: transport-independent models.
- `src/securesense/simulation`: simulated sensor source.
- `src/securesense/repositories`: future persistence boundary.

## Planned secure data path
1. Sensor produces a structured reading.
2. Sender serializes a canonical payload.
3. Sender builds associated data (protocol version, device ID, sequence).
4. Sender encrypts with Ascon-AEAD128 and a unique nonce.
5. Sender transmits version, device ID, sequence, nonce, ciphertext and tag.
6. Receiver authenticates before releasing plaintext.
7. Receiver enforces replay/freshness policy.
8. Metrics are recorded without logging keys.

For end-to-end sensor-to-server protection, encryption must happen on the ESP32 before the packet crosses the network.
