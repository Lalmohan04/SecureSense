
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
VECTOR_FILE = (
    ROOT / "scripts" / "ascon-c-reference" / "crypto_aead"
    / "asconaead128" / "LWC_AEAD_KAT_128_128.txt"
)
PYTHON_REFERENCE = ROOT / "scripts" / "pyascon-reference"

sys.path.insert(0, str(PYTHON_REFERENCE))
import ascon

def read_vectors(path):
    vectors = []
    for block in path.read_text(encoding="utf-8").strip().split("\n\n"):
        fields = {}
        for line in block.splitlines():
            name, value = line.split(" = ", 1)
            fields[name] = value.strip()
        if "Count" in fields:
            vectors.append(fields)
    return vectors

vectors = read_vectors(VECTOR_FILE)
passed = 0
first_mismatch = None

for vector in vectors:
    key = bytes.fromhex(vector["Key"])
    nonce = bytes.fromhex(vector["Nonce"])
    associated_data = bytes.fromhex(vector["AD"])
    plaintext = bytes.fromhex(vector["PT"])
    expected = bytes.fromhex(vector["CT"])

    actual = ascon.ascon_encrypt(
        key, nonce, associated_data, plaintext,
        variant="Ascon-AEAD128",
    )

    if actual == expected:
        passed += 1
    elif first_mismatch is None:
        first_mismatch = {
            "count": vector["Count"],
            "expected": expected.hex().upper(),
            "actual": actual.hex().upper(),
        }

print(f"Total vectors: {len(vectors)}")
print(f"Matching vectors: {passed}")
print(f"Mismatching vectors: {len(vectors) - passed}")

if first_mismatch:
    print(f"First mismatch: Count {first_mismatch['count']}")
    print(f"Expected: {first_mismatch['expected']}")
    print(f"Actual:   {first_mismatch['actual']}")
else:
    print("All vectors match.")
