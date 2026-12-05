from dataclasses import dataclass
import random


@dataclass(frozen=True)
class SensorReading:
    device_id: str
    temperature_c: float
    humidity_percent: float
    sequence: int


def generate_demo_reading(sequence: int, seed: int | None = None) -> SensorReading:
    # A seeded PRNG is for reproducible simulation only, never for cryptographic keys.
    rng = random.Random(seed)
    return SensorReading(
        device_id="SENSOR_01",
        temperature_c=round(rng.uniform(18.0, 35.0), 2),
        humidity_percent=round(rng.uniform(25.0, 75.0), 2),
        sequence=sequence,
    )
