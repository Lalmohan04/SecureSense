
import json
import threading
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from securesense.crypto.ascon_adapter import (
    AsconAead128Backend,
    AsconAuthenticationError,
)


class EncryptedPacketError(ValueError):
    """The encrypted packet could not be authenticated or decoded."""


class ReplayDetected(ValueError):
    """The packet sequence is not newer than the last accepted sequence."""


class CryptoKeyNotConfigured(RuntimeError):
    """No valid Ascon key has been configured."""


class DecryptedSensorPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    temperature_c: float = Field(ge=-40, le=125, allow_inf_nan=False)
    humidity_percent: float = Field(ge=0, le=100, allow_inf_nan=False)


@dataclass(frozen=True)
class VerifiedSensorEvent:
    device_id: str
    protocol_version: int
    sequence: int
    temperature_c: float
    humidity_percent: float


class EncryptedSensorService:
    """Single-process prototype for authenticated sensor packet ingestion."""

    def __init__(self, key: bytes) -> None:
        if not isinstance(key, bytes) or len(key) != 16:
            raise CryptoKeyNotConfigured("ASCON_KEY_HEX must encode exactly 16 bytes.")

        self._key = key
        self._backend = AsconAead128Backend()
        self._last_sequence: dict[str, int] = {}
        self._lock = threading.Lock()

    @staticmethod
    def associated_data(
        protocol_version: int,
        device_id: str,
        sequence: int,
    ) -> bytes:
        metadata = {
            "protocol_version": protocol_version,
            "device_id": device_id,
            "sequence": sequence,
        }
        return json.dumps(
            metadata,
            sort_keys=True,
            separators=(",", ":"),
        ).encode("utf-8")

    def accept_packet(
        self,
        *,
        protocol_version: int,
        device_id: str,
        sequence: int,
        nonce: bytes,
        ciphertext: bytes,
        tag: bytes,
    ) -> VerifiedSensorEvent:
        associated_data = self.associated_data(
            protocol_version,
            device_id,
            sequence,
        )

        try:
            plaintext = self._backend.decrypt(
                self._key,
                nonce,
                ciphertext,
                tag,
                associated_data,
            )
        except (AsconAuthenticationError, ValueError) as exc:
            raise EncryptedPacketError(
                "Encrypted packet authentication failed."
            ) from exc

        try:
            payload = DecryptedSensorPayload.model_validate_json(plaintext)
        except (ValidationError, ValueError) as exc:
            raise EncryptedPacketError(
                "Authenticated sensor payload is invalid."
            ) from exc

        # Only authenticated, valid packets can advance replay state.
        # The lock makes check-and-update atomic within this process.
        with self._lock:
            previous = self._last_sequence.get(device_id)
            if previous is not None and sequence <= previous:
                raise ReplayDetected("Duplicate or stale sensor sequence.")

            self._last_sequence[device_id] = sequence

        return VerifiedSensorEvent(
            device_id=device_id,
            protocol_version=protocol_version,
            sequence=sequence,
            temperature_c=payload.temperature_c,
            humidity_percent=payload.humidity_percent,
        )
