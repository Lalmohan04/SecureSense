
import logging
from datetime import datetime, timezone
from functools import lru_cache

from fastapi import APIRouter, Header, HTTPException, Request, status

from apps.api.schemas.encrypted_sensor import EncryptedSensorEventIn
from apps.api.schemas.encrypted_sensor_out import EncryptedSensorEventOut
from securesense.config import get_settings
from securesense.services.encrypted_sensor_service import (
    CryptoKeyNotConfigured,
    EncryptedPacketError,
    EncryptedSensorService,
    ReplayDetected,
)

logger = logging.getLogger("securesense.security")

router = APIRouter(tags=["encrypted-sensor"])


def log_security_event(
    source: str,
    outcome: str,
    status_code: int,
    device_id: str = "-",
    sequence: int | str = "-",
) -> None:
    """Log request metadata without recording sensitive packet contents."""
    logger.info(
        "security_event source=%s outcome=%s status=%s "
        "device_id=%s sequence=%s",
        source,
        outcome,
        status_code,
        device_id,
        sequence,
    )


@lru_cache(maxsize=1)
def build_service() -> EncryptedSensorService:
    settings = get_settings()
    raw_key = settings.crypto_key_hex

    if not raw_key:
        raise CryptoKeyNotConfigured("ASCON_KEY_HEX is not configured.")

    try:
        key = bytes.fromhex(raw_key)
    except ValueError as exc:
        raise CryptoKeyNotConfigured("ASCON_KEY_HEX is invalid.") from exc

    return EncryptedSensorService(key)


@router.post(
    "/sensor/events/encrypted",
    response_model=EncryptedSensorEventOut,
    status_code=status.HTTP_202_ACCEPTED,
)
def ingest_encrypted_sensor_event(
    event: EncryptedSensorEventIn,
    request: Request,
    source: str | None = Header(
        default=None,
        alias="X-SecureSense-Source",
    ),
) -> EncryptedSensorEventOut:
    request_source = source or "unknown"

    # Restrict the source label so arbitrary header contents aren't logged.
    allowed_sources = {
        "live_simulator",
        "manual_test",
        "security_lab",
    }
    if request_source not in allowed_sources:
        request_source = "unknown"

    try:
        service = build_service()
        verified = service.accept_packet(
            protocol_version=event.protocol_version,
            device_id=event.device_id,
            sequence=event.sequence,
            nonce=bytes.fromhex(event.nonce_hex),
            ciphertext=bytes.fromhex(event.ciphertext_hex),
            tag=bytes.fromhex(event.tag_hex),
        )

    except CryptoKeyNotConfigured as exc:
        log_security_event(
            request_source,
            "configuration_error",
            status.HTTP_503_SERVICE_UNAVAILABLE,
            event.device_id,
            event.sequence,
        )
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Encrypted ingestion is not configured.",
        ) from exc

    except ReplayDetected as exc:
        log_security_event(
            request_source,
            "replay_rejected",
            status.HTTP_409_CONFLICT,
            event.device_id,
            event.sequence,
        )
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Duplicate or stale sensor packet.",
        ) from exc

    except EncryptedPacketError as exc:
        log_security_event(
            request_source,
            "authentication_or_packet_rejected",
            status.HTTP_400_BAD_REQUEST,
            event.device_id,
            event.sequence,
        )
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid encrypted sensor packet.",
        ) from exc

    log_security_event(
        request_source,
        "accepted",
        status.HTTP_202_ACCEPTED,
        verified.device_id,
        verified.sequence,
    )

    return EncryptedSensorEventOut(
        accepted=True,
        device_id=verified.device_id,
        sequence=verified.sequence,
        temperature_c=verified.temperature_c,
        humidity_percent=verified.humidity_percent,
        received_at=datetime.now(timezone.utc),
    )
