
import pytest

from securesense.crypto.ascon_adapter import (
    AsconAead128Backend,
    AsconAuthenticationError,
)


@pytest.fixture
def backend():
    return AsconAead128Backend()


@pytest.fixture
def sample():
    return {
        "key": bytes(range(16)),
        "nonce": bytes(range(16, 32)),
        "plaintext": b"SecureSense temperature=24.5",
        "associated_data": b"v1|SENSOR_01|sequence=1",
    }


def test_encrypt_decrypt_round_trip(backend, sample):
    ciphertext, tag = backend.encrypt(
        sample["key"],
        sample["nonce"],
        sample["plaintext"],
        sample["associated_data"],
    )

    assert len(tag) == 16
    assert backend.decrypt(
        sample["key"],
        sample["nonce"],
        ciphertext,
        tag,
        sample["associated_data"],
    ) == sample["plaintext"]


def test_wrong_key_is_rejected(backend, sample):
    ciphertext, tag = backend.encrypt(
        sample["key"], sample["nonce"], sample["plaintext"],
        sample["associated_data"],
    )
    wrong_key = bytes([sample["key"][0] ^ 1]) + sample["key"][1:]

    with pytest.raises(AsconAuthenticationError):
        backend.decrypt(
            wrong_key, sample["nonce"], ciphertext, tag,
            sample["associated_data"],
        )


def test_modified_ciphertext_is_rejected(backend, sample):
    ciphertext, tag = backend.encrypt(
        sample["key"], sample["nonce"], sample["plaintext"],
        sample["associated_data"],
    )
    modified = bytes([ciphertext[0] ^ 1]) + ciphertext[1:]

    with pytest.raises(AsconAuthenticationError):
        backend.decrypt(
            sample["key"], sample["nonce"], modified, tag,
            sample["associated_data"],
        )


def test_modified_tag_is_rejected(backend, sample):
    ciphertext, tag = backend.encrypt(
        sample["key"], sample["nonce"], sample["plaintext"],
        sample["associated_data"],
    )
    modified_tag = tag[:-1] + bytes([tag[-1] ^ 1])

    with pytest.raises(AsconAuthenticationError):
        backend.decrypt(
            sample["key"], sample["nonce"], ciphertext, modified_tag,
            sample["associated_data"],
        )


def test_modified_associated_data_is_rejected(backend, sample):
    ciphertext, tag = backend.encrypt(
        sample["key"], sample["nonce"], sample["plaintext"],
        sample["associated_data"],
    )

    with pytest.raises(AsconAuthenticationError):
        backend.decrypt(
            sample["key"], sample["nonce"], ciphertext, tag,
            b"v1|SENSOR_02|sequence=1",
        )


def test_invalid_key_length_is_rejected(backend, sample):
    with pytest.raises(ValueError):
        backend.encrypt(
            b"short", sample["nonce"], sample["plaintext"],
            sample["associated_data"],
        )


def test_invalid_tag_length_is_rejected(backend, sample):
    with pytest.raises(ValueError):
        backend.decrypt(
            sample["key"], sample["nonce"], b"ciphertext", b"short",
            sample["associated_data"],
        )
