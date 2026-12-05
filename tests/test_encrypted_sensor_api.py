
import json
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from apps.api.routes import encrypted_sensor as encrypted_route
from securesense.crypto.ascon_adapter import AsconAead128Backend
from securesense.services.encrypted_sensor_service import (
    EncryptedSensorService,
)

client = TestClient(app)
KEY = bytes(range(16))
DEVICE_ID = "SENSOR_TEST"


@pytest.fixture(autouse=True)
def configure_test_key(monkeypatch):
    encrypted_route.build_service.cache_clear()
    monkeypatch.setattr(
        encrypted_route,
        "get_settings",
        lambda: SimpleNamespace(crypto_key_hex=KEY.hex()),
    )
    yield
    encrypted_route.build_service.cache_clear()



import os


# Keep your existing imports and constants.

def make_packet(sequence=1, device_id=DEVICE_ID):
    nonce = os.urandom(16)

    metadata = EncryptedSensorService.associated_data(
        1, device_id, sequence
    )
    plaintext = json.dumps(
        {"temperature_c": 24.5, "humidity_percent": 50.0},
        separators=(",", ":"),
    ).encode()

    ciphertext, tag = AsconAead128Backend().encrypt(
        KEY, nonce, plaintext, metadata
    )

    return {
        "protocol_version": 1,
        "device_id": device_id,
        "sequence": sequence,
        "nonce_hex": nonce.hex(),
        "ciphertext_hex": ciphertext.hex(),
        "tag_hex": tag.hex(),
    }



def test_accepts_valid_encrypted_event():
    response = client.post(
        "/api/v1/sensor/events/encrypted",
        json=make_packet(1),
    )

    assert response.status_code == 202
    assert response.json()["accepted"] is True
    assert response.json()["temperature_c"] == 24.5


def test_rejects_modified_ciphertext():
    packet = make_packet(2)
    ciphertext = bytearray.fromhex(packet["ciphertext_hex"])
    ciphertext[0] ^= 1
    packet["ciphertext_hex"] = ciphertext.hex()

    response = client.post(
        "/api/v1/sensor/events/encrypted",
        json=packet,
    )

    assert response.status_code == 400


def test_rejects_replayed_sequence():
    packet = make_packet(3)

    first = client.post(
        "/api/v1/sensor/events/encrypted", json=packet
    )
    second = client.post(
        "/api/v1/sensor/events/encrypted", json=packet
    )

    assert first.status_code == 202
    assert second.status_code == 409


def test_missing_key_disables_encrypted_ingestion(monkeypatch):
    encrypted_route.build_service.cache_clear()
    monkeypatch.setattr(
        encrypted_route,
        "get_settings",
        lambda: SimpleNamespace(crypto_key_hex=None),
    )

    response = client.post(
        "/api/v1/sensor/events/encrypted",
        json=make_packet(4),
    )

    assert response.status_code == 503

def test_rejects_modified_sequence_metadata():
    packet = make_packet(10)
    packet["sequence"] = 11  # Ciphertext was authenticated for sequence 10.

    response = client.post(
        "/api/v1/sensor/events/encrypted",
        json=packet,
    )

    assert response.status_code == 400


def test_rejects_authenticated_invalid_sensor_payload():
    sequence = 12
    nonce = sequence.to_bytes(16, "big")
    associated_data = EncryptedSensorService.associated_data(
        1, DEVICE_ID, sequence
    )
    invalid_plaintext = json.dumps(
        {"temperature_c": 200, "humidity_percent": 50.0},
        separators=(",", ":"),
    ).encode()

    ciphertext, tag = AsconAead128Backend().encrypt(
        KEY, nonce, invalid_plaintext, associated_data
    )

    packet = {
        "protocol_version": 1,
        "device_id": DEVICE_ID,
        "sequence": sequence,
        "nonce_hex": nonce.hex(),
        "ciphertext_hex": ciphertext.hex(),
        "tag_hex": tag.hex(),
    }

    response = client.post(
        "/api/v1/sensor/events/encrypted",
        json=packet,
    )

    assert response.status_code == 400

def test_sequence_tracking_is_isolated_by_device():
    first = client.post(
        "/api/v1/sensor/events/encrypted",
        json=make_packet(10, device_id="SENSOR_A"),
    )
    second = client.post(
        "/api/v1/sensor/events/encrypted",
        json=make_packet(1, device_id="SENSOR_B"),
    )

    assert first.status_code == 202
    assert second.status_code == 202


def test_failed_authentication_does_not_consume_sequence():
    packet = make_packet(20)
    tampered = packet.copy()
    tampered["tag_hex"] = "00" * 16

    rejected = client.post(
        "/api/v1/sensor/events/encrypted",
        json=tampered,
    )
    valid = client.post(
        "/api/v1/sensor/events/encrypted",
        json=packet,
    )

    assert rejected.status_code == 400
    assert valid.status_code == 202
