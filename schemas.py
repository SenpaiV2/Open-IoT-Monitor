from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict

class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=2, max_length=80, pattern=r"^[a-zA-Z0-9_-]+$")
    name: str = Field(min_length=2, max_length=120)
    location: str = Field(default="Unassigned", max_length=120)
    temperature_limit: float = Field(default=40.0, ge=-40, le=150)
    power_limit: float = Field(default=1500.0, ge=0, le=100000)

class DeviceUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=120)
    location: str | None = Field(default=None, max_length=120)
    temperature_limit: float | None = Field(default=None, ge=-40, le=150)
    power_limit: float | None = Field(default=None, ge=0, le=100000)

class DeviceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    device_id: str
    name: str
    location: str
    temperature_limit: float
    power_limit: float

class TelemetryCreate(BaseModel):
    device_id: str
    temperature: float | None = Field(default=None, ge=-100, le=250)
    humidity: float | None = Field(default=None, ge=0, le=100)
    power_w: float | None = Field(default=None, ge=0, le=100000)
    voltage_v: float | None = Field(default=None, ge=0, le=1000)

class TelemetryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    device_id: str
    temperature: float | None
    humidity: float | None
    power_w: float | None
    voltage_v: float | None
    recorded_at: datetime
