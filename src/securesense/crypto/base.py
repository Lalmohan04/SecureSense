from typing import Protocol


class AeadBackend(Protocol):
    def encrypt(
        self, key: bytes, nonce: bytes, plaintext: bytes, associated_data: bytes
    ) -> tuple[bytes, bytes]:
        # Return (ciphertext, authentication_tag).
        ...

    def decrypt(
        self, key: bytes, nonce: bytes, ciphertext: bytes, tag: bytes, associated_data: bytes
    ) -> bytes:
        # Return plaintext only after successful authentication.
        ...
