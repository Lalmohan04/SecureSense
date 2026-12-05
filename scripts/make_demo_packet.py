
import json
import os

from securesense.config import get_settings
from securesense.crypto.ascon_adapter import AsconAead128Backend
from securesense.services.encrypted_sensor_service import EncryptedSensorService

settings = get_settings()
if not settings.crypto_key_hex:
    raise SystemExit("ASCON_KEY_HEX is missing from .env")

key = bytes.fromhex(settings.crypto_key_hex)
if len(key) != 16:
    raise SystemExit("ASCON_KEY_HEX must encode exactly 16 bytes")

device_id = "SENSOR_LIVE_01"
sequence = 2
nonce = os.urandom(16)

associated_data = EncryptedSensorService.associated_data(
    1, device_id, sequence
)
plaintext = json.dumps(
    {"temperature_c": 24.5, "humidity_percent": 50.0},
    separators=(",", ":"),
).encode("utf-8")

ciphertext, tag = AsconAead128Backend().encrypt(
    key, nonce, plaintext, associated_data
)

print(json.dumps({
    "protocol_version": 1,
    "device_id": device_id,
    "sequence": sequence,
    "nonce_hex": nonce.hex(),
    "ciphertext_hex": ciphertext.hex(),
    "tag_hex": tag.hex(),
}, indent=2))
