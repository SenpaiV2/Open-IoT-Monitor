from datetime import datetime, timedelta, timezone
from sqlalchemy import select
from sqlalchemy.orm import Session
from .models import Device, Telemetry

def energy_kwh(readings: list[Telemetry]) -> float:
    \"\"\"Integrate power readings using trapezoids; ignore gaps over 30 minutes.\"\"\"
    points = sorted(readings, key=lambda x: x.recorded_at)
    total_wh = 0.0
    for left, right in zip(points, points[1:]):
        if left.power_w is None or right.power_w is None:
            continue
        t1 = left.recorded_at
        t2 = right.recorded_at
        if t1.tzinfo is None:
            t1 = t1.replace(tzinfo=timezone.utc)
        if t2.tzinfo is None:
            t2 = t2.replace(tzinfo=timezone.utc)
        hours = (t2 - t1).total_seconds() / 3600
        if 0 < hours <= 0.5:
            total_wh += ((left.power_w + right.power_w) / 2) * hours
    return round(total_wh / 1000, 4)

def recent_readings(db: Session, device_id: str, limit: int = 100):
    return list(db.scalars(
        select(Telemetry).where(Telemetry.device_id == device_id)
        .order_by(Telemetry.recorded_at.desc()).limit(limit)
    ))

def build_alerts(db: Session):
    alerts = []
    devices = list(db.scalars(select(Device)))
    for device in devices:
        latest = db.scalar(
            select(Telemetry).where(Telemetry.device_id == device.device_id)
            .order_by(Telemetry.recorded_at.desc()).limit(1)
        )
        if not latest:
            continue
        if latest.temperature is not None and latest.temperature > device.temperature_limit:
            alerts.append({"device_id": device.device_id, "device": device.name,
                           "type": "High temperature", "value": latest.temperature,
                           "limit": device.temperature_limit, "unit": "°C"})
        if latest.power_w is not None and latest.power_w > device.power_limit:
            alerts.append({"device_id": device.device_id, "device": device.name,
                           "type": "High power", "value": latest.power_w,
                           "limit": device.power_limit, "unit": "W"})
    return alerts
