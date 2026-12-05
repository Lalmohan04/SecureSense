
from pydantic import BaseModel, ConfigDict, Field


class EncryptedSensorEventIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    protocol_version: int = Field(ge=1, le=1)
    device_id: str = Field(
        min_length=1,
        max_length=64,
        pattern=r"^[A-Za-z0-9_-]+$",
    )
    sequence: int = Field(ge=0)
    nonce_hex: str = Field(pattern=r"^[0-9a-fA-F]{32}$")
    ciphertext_hex: str = Field(
        pattern=r"^(?:[0-9a-fA-F]{2})*$",
        max_length=8192,
    )
    tag_hex: str = Field(pattern=r"^[0-9a-fA-F]{32}$")
