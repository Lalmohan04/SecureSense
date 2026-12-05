
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_DIR = ROOT / "scripts" / "pyascon-reference"
VECTOR_FILE = (
    ROOT / "scripts" / "ascon-c-reference" / "crypto_aead"
    / "asconaead128" / "LWC_AEAD_KAT_128_128.txt"
)

sys.path.insert(0, str(REFERENCE_DIR))
import ascon


def load_vectors():
    content = VECTOR_FILE.read_text(encoding="utf-8-sig").strip()
    vectors = []

    for block in content.split("\n\n"):
        fields = {}
        for line in block.splitlines():
            name, value = line.split(" = ", 1)
            fields[name] = value.strip()

        if "Count" in fields:
            vectors.append({
                "count": int(fields["Count"]),
                "key": bytes.fromhex(fields["Key"]),
                "nonce": bytes.fromhex(fields["Nonce"]),
                "ad": bytes.fromhex(fields["AD"]),
                "plaintext": bytes.fromhex(fields["PT"]),
                "ciphertext": bytes.fromhex(fields["CT"]),
            })

    return vectors


VECTORS = load_vectors()


@pytest.mark.parametrize("vector", VECTORS, ids=lambda v: f"kat-{v['count']}")
def test_official_vector_encryption(vector):
    actual = ascon.ascon_encrypt(
        vector["key"],
        vector["nonce"],
        vector["ad"],
        vector["plaintext"],
        variant="Ascon-AEAD128",
    )
    assert actual == vector["ciphertext"]


@pytest.mark.parametrize("vector", VECTORS, ids=lambda v: f"kat-{v['count']}")
def test_official_vector_decryption(vector):
    actual = ascon.ascon_decrypt(
        vector["key"],
        vector["nonce"],
        vector["ad"],
        vector["ciphertext"],
        variant="Ascon-AEAD128",
    )
    assert actual == vector["plaintext"]


def test_wrong_key_is_rejected():
    vector = VECTORS[0]
    wrong_key = bytes([vector["key"][0] ^ 1]) + vector["key"][1:]

    result = ascon.ascon_decrypt(
        wrong_key,
        vector["nonce"],
        vector["ad"],
        vector["ciphertext"],
        variant="Ascon-AEAD128",
    )
    assert result is None


def test_modified_ciphertext_is_rejected():
    vector = next(v for v in VECTORS if v["plaintext"])
    modified = bytearray(vector["ciphertext"])
    modified[0] ^= 1

    result = ascon.ascon_decrypt(
        vector["key"],
        vector["nonce"],
        vector["ad"],
        bytes(modified),
        variant="Ascon-AEAD128",
    )
    assert result is None


def test_invalid_authentication_tag_is_rejected():
    vector = VECTORS[0]
    modified = bytearray(vector["ciphertext"])
    modified[-1] ^= 1

    result = ascon.ascon_decrypt(
        vector["key"],
        vector["nonce"],
        vector["ad"],
        bytes(modified),
        variant="Ascon-AEAD128",
    )
    assert result is None