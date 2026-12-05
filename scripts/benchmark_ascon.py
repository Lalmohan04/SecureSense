
"""Reproducible microbenchmark for the SecureSense Ascon-AEAD128 backend.

Measures cryptographic operation latency on the current Python environment.
These are software-only measurements, not ESP32 hardware benchmarks.
"""

import argparse
import csv
import os
import platform
import statistics
import sys
import time
from pathlib import Path

# Allow running this script directly from the repository root.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from securesense.crypto.ascon_adapter import AsconAead128Backend


PAYLOAD_SIZES = (32, 128, 512, 1024)
WARMUP_ROUNDS = 10


def percentile(values, percent):
    """Return a simple nearest-rank percentile in milliseconds."""
    ordered = sorted(values)
    index = max(0, int((percent / 100) * len(ordered) + 0.999999) - 1)
    return ordered[min(index, len(ordered) - 1)] / 1_000_000


def measure(size_bytes, iterations, backend, key):
    encryption_ns = []
    decryption_ns = []
    payload = os.urandom(size_bytes)
    associated_data = b"SecureSense benchmark v1"

    # Warm up the implementation before collecting measurements.
    for _ in range(WARMUP_ROUNDS):
        nonce = os.urandom(16)
        ciphertext, tag = backend.encrypt(
            key, nonce, payload, associated_data
        )
        recovered = backend.decrypt(
            key, nonce, ciphertext, tag, associated_data
        )
        if recovered != payload:
            raise RuntimeError("Warm-up round-trip verification failed")

    # Use a fresh nonce for every encryption under this key.
    for _ in range(iterations):
        nonce = os.urandom(16)

        start = time.perf_counter_ns()
        ciphertext, tag = backend.encrypt(
            key, nonce, payload, associated_data
        )
        encryption_ns.append(time.perf_counter_ns() - start)

        start = time.perf_counter_ns()
        recovered = backend.decrypt(
            key, nonce, ciphertext, tag, associated_data
        )
        decryption_ns.append(time.perf_counter_ns() - start)

        if recovered != payload:
            raise RuntimeError("Round-trip verification failed")

    encryption_mean_ns = statistics.mean(encryption_ns)
    decryption_mean_ns = statistics.mean(decryption_ns)

    return {
        "payload_bytes": size_bytes,
        "iterations": iterations,
        "encryption_mean_ms": encryption_mean_ns / 1_000_000,
        "encryption_median_ms": statistics.median(encryption_ns) / 1_000_000,
        "encryption_p95_ms": percentile(encryption_ns, 95),
        "encryption_stddev_ms": (
            statistics.pstdev(encryption_ns) / 1_000_000
        ),
        "encryption_throughput_bytes_s": (
            size_bytes * 1_000_000_000 / encryption_mean_ns
        ),
        "decryption_mean_ms": decryption_mean_ns / 1_000_000,
        "decryption_median_ms": statistics.median(decryption_ns) / 1_000_000,
        "decryption_p95_ms": percentile(decryption_ns, 95),
        "decryption_stddev_ms": (
            statistics.pstdev(decryption_ns) / 1_000_000
        ),
        "decryption_throughput_bytes_s": (
            size_bytes * 1_000_000_000 / decryption_mean_ns
        ),
    }


def main():
    parser = argparse.ArgumentParser(
        description="Benchmark the SecureSense Ascon-AEAD128 backend"
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=200,
        help="Measured iterations per payload size (default: 200)",
    )
    parser.add_argument(
        "--output",
        default="results/ascon_benchmark_results.csv",
        help="Output CSV path relative to the project root",
    )
    args = parser.parse_args()

    if args.iterations < 1:
        parser.error("--iterations must be at least 1")

    # This key is generated only in memory and is not read from .env or saved.
    # It is for benchmarking only, not for application or production use.
    key = os.urandom(16)
    backend = AsconAead128Backend()

    output_path = ROOT / args.output
    output_path.parent.mkdir(parents=True, exist_ok=True)

    print("SecureSense Ascon-AEAD128 software benchmark")
    print(f"Python: {sys.version.split()[0]}")
    print(f"Platform: {platform.platform()}")
    print(f"Iterations per size: {args.iterations}")
    print("Payload sizes: 32, 128, 512, 1024 bytes")
    print("Verifying every encryption/decryption round trip...\n")

    rows = []
    for size in PAYLOAD_SIZES:
        row = measure(size, args.iterations, backend, key)
        rows.append(row)
        print(
            f"{size:4} bytes | "
            f"enc mean {row['encryption_mean_ms']:.4f} ms | "
            f"dec mean {row['decryption_mean_ms']:.4f} ms | "
            f"enc {row['encryption_throughput_bytes_s']:.0f} B/s | "
            f"dec {row['decryption_throughput_bytes_s']:.0f} B/s"
        )

    with output_path.open("w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nResults saved to: {output_path}")
    print("Note: results measure this Python environment, not ESP32 hardware.")


if __name__ == "__main__":
    main()

