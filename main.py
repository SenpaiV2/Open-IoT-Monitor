from datetime import datetime, timedelta, timezone
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .database import Base, engine, get_db
from .models import Device, Telemetry
from .schemas import DeviceCreate, DeviceUpdate, DeviceOut, TelemetryCreate, TelemetryOut
from .services import recent_readings, energy_kwh, build_alerts

Base.metadata.create_all(bind=engine)
app = FastAPI(title="OpenIoT Monitor API", version="1.0.0",
              description="Open-source IoT telemetry and energy monitoring starter.")

@app.get("/", include_in_schema=False)
def dashboard():
    return FileResponse(Path(__file__).resolve().parent.parent / "static" / "index.html")

@app.get("/api/health")
def health():
    return {"status": "ok", "service": "OpenIoT Monitor"}

@app.get("/api/devices", response_model=list[DeviceOut])
def list_devices(db: Session = Depends(get_db)):
    return list(db.scalars(select(Device).order_by(Device.id)))

@app.post("/api/devices", response_model=DeviceOut, status_code=201)
def create_device(payload: DeviceCreate, db: Session = Depends(get_db)):
    device = Device(**payload.model_dump())
    db.add(device)
    try:
        db.commit()
        db.refresh(device)
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "A device with this device_id already exists.")
    return device

@app.get("/api/devices/{device_id}", response_model=DeviceOut)
def get_device(device_id: str, db: Session = Depends(get_db)):
    device = db.scalar(select(Device).where(Device.device_id == device_id))
    if not device:
        raise HTTPException(404, "Device not found.")
    return device

@app.patch("/api/devices/{device_id}", response_model=DeviceOut)
def update_device(device_id: str, payload: DeviceUpdate, db: Session = Depends(get_db)):
    device = db.scalar(select(Device).where(Device.device_id == device_id))
    if not device:
        raise HTTPException(404, "Device not found.")
    for key, value in payload.model_dump(exclude_unset=True).items():
        if value is not None:
            setattr(device, key, value)
    db.commit()
    db.refresh(device)
    return device

@app.delete("/api/devices/{device_id}", status_code=204)
def delete_device(device_id: str, db: Session = Depends(get_db)):
    device = db.scalar(select(Device).where(Device.device_id == device_id))
    if not device:
        raise HTTPException(404, "Device not found.")
    db.delete(device)
    db.commit()

@app.post("/api/telemetry", response_model=TelemetryOut, status_code=201)
def ingest_telemetry(payload: TelemetryCreate, db: Session = Depends(get_db)):
    device = db.scalar(select(Device).where(Device.device_id == payload.device_id))
    if not device:
        raise HTTPException(404, "Register this device before sending telemetry.")
    reading = Telemetry(**payload.model_dump())
    db.add(reading)
    db.commit()
    db.refresh(reading)
    return reading

@app.get("/api/devices/{device_id}/telemetry", response_model=list[TelemetryOut])
def device_telemetry(device_id: str, limit: int = 100, db: Session = Depends(get_db)):
    if not db.scalar(select(Device).where(Device.device_id == device_id)):
        raise HTTPException(404, "Device not found.")
    if not 1 <= limit <= 500:
        raise HTTPException(422, "limit must be between 1 and 500.")
    return recent_readings(db, device_id, limit)

@app.get("/api/alerts")
def alerts(db: Session = Depends(get_db)):
    return build_alerts(db)

@app.get("/api/summary")
def summary(db: Session = Depends(get_db)):
    devices = list(db.scalars(select(Device)))
    since = datetime.now(timezone.utc) - timedelta(hours=24)
    result = []
    for device in devices:
        readings = list(db.scalars(
            select(Telemetry).where(Telemetry.device_id == device.device_id)
            .order_by(Telemetry.recorded_at.desc()).limit(500)
        ))
        latest = readings[0] if readings else None
        day_readings = [r for r in readings if (
            (r.recorded_at.replace(tzinfo=timezone.utc) if r.recorded_at.tzinfo is None else r.recorded_at) >= since
        )]
        result.append({
            "device_id": device.device_id, "name": device.name, "location": device.location,
            "latest": TelemetryOut.model_validate(latest).model_dump(mode="json") if latest else None,
            "energy_kwh_24h_estimate": energy_kwh(day_readings),
            "reading_count_24h": len(day_readings)
        })
    return {"device_count": len(devices), "active_device_count": sum(1 for x in result if x["latest"]),
            "alerts": len(build_alerts(db)), "devices": result}
