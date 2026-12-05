
from ._ascon_reference import ascon_decrypt, ascon_encrypt


class AsconBackendNotConfigured(RuntimeError):
    """Raised when the Ascon backend cannot be initialized."""


class AsconAuthenticationError(ValueError):
    """Raised when authenticated decryption fails."""


class AsconAead128Backend:
    """Adapter for the verified Ascon-AEAD128 reference implementation."""

    algorithm_name = "Ascon-AEAD128 (NIST SP 800-232)"
    nonce_size_bytes = 16
    key_size_bytes = 16
    tag_size_bytes = 16

    def encrypt(
        self,
        key: bytes,
        nonce: bytes,
        plaintext: bytes,
        associated_data: bytes,
    ) -> tuple[bytes, bytes]:
        self._validate_inputs(key, nonce, plaintext, associated_data)

        combined = ascon_encrypt(
            key,
            nonce,
            associated_data,
            plaintext,
            variant="Ascon-AEAD128",
        )

        if len(combined) < self.tag_size_bytes:
            raise RuntimeError("Ascon returned an invalid ciphertext/tag result.")

        return combined[:-self.tag_size_bytes], combined[-self.tag_size_bytes:]

    def decrypt(
        self,
        key: bytes,
        nonce: bytes,
        ciphertext: bytes,
        tag: bytes,
        associated_data: bytes,
    ) -> bytes:
        self._validate_inputs(key, nonce, ciphertext, associated_data)

        if not isinstance(tag, bytes) or len(tag) != self.tag_size_bytes:
            raise ValueError("Authentication tag must be exactly 16 bytes.")

        plaintext = ascon_decrypt(
            key,
            nonce,
            associated_data,
            ciphertext + tag,
            variant="Ascon-AEAD128",
        )

        if plaintext is None:
            raise AsconAuthenticationError(
                "Ascon authentication failed; plaintext was rejected."
            )

        return plaintext

    def _validate_inputs(
        self,
        key: bytes,
        nonce: bytes,
        data: bytes,
        associated_data: bytes,
    ) -> None:
        if not isinstance(key, bytes) or len(key) != self.key_size_bytes:
            raise ValueError("Key must be exactly 16 bytes.")

        if not isinstance(nonce, bytes) or len(nonce) != self.nonce_size_bytes:
            raise ValueError("Nonce must be exactly 16 bytes.")

        if not isinstance(data, bytes):
            raise TypeError("Data must be bytes.")

        if not isinstance(associated_data, bytes):
            raise TypeError("Associated data must be bytes.")
