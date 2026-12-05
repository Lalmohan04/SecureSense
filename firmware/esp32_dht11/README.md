# ESP32 + DHT11 integration plan

Common DHT11 module wiring (check your board/module documentation):
- VCC -> ESP32 3V3
- GND -> ESP32 GND
- DATA -> GPIO 4 (configurable)
- Add a pull-up resistor only if the module does not already include one.

Hardware-mode security requirement: the ESP32 must encrypt readings with a verified SP 800-232 Ascon-AEAD128 implementation before sending to the API. Do not send plaintext and describe server-side encryption as end-to-end protection.

Before implementing firmware:
1. Select a maintained embedded implementation explicitly supporting SP 800-232.
2. Verify official test vectors.
3. Define a versioned packet format shared with Python.
4. Provision device keys securely.
5. Ensure nonce uniqueness and add sequence-based replay protection.
6. Prefer HTTPS and document the threat model.

The first milestone is laptop-only; hardware support is a later integration phase.
