from datetime import datetime
from pydantic import BaseModel


class EncryptedSensorEventOut(BaseModel):
    accepted: bool
    device_id: str
    sequence: int
    temperature_c: float
    humidity_percent: float
    received_at: datetime