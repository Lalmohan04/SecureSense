from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class SensorEventIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    device_id: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    temperature_c: float = Field(ge=-40, le=125)
    humidity_percent: float = Field(ge=0, le=100)
    sequence: int = Field(ge=0)
    mode: str = Field(default="simulation", pattern=r"^simulation$")


class SensorEventOut(BaseModel):
    accepted: bool
    event_id: str
    received_at: datetime
    message: str
