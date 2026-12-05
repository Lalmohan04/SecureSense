from dataclasses import dataclass


@dataclass(frozen=True)
class EncryptedPacket:
    # Wire-level packet contract; ciphertext and tag are binary values.
    protocol_version: int
    device_id: str
    sequence: int
    nonce: bytes
    ciphertext: bytes
    tag: bytes
