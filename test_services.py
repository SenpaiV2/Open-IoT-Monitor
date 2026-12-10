from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from app.services import energy_kwh

def test_energy_uses_trapezoidal_integration():
    start=datetime(2025,1,1,tzinfo=timezone.utc)
    rows=[
        SimpleNamespace(recorded_at=start,power_w=100),
        SimpleNamespace(recorded_at=start+timedelta(minutes=30),power_w=200),
    ]
    assert energy_kwh(rows)==0.075

def test_energy_ignores_large_gaps():
    start=datetime(2025,1,1,tzinfo=timezone.utc)
    rows=[
        SimpleNamespace(recorded_at=start,power_w=100),
        SimpleNamespace(recorded_at=start+timedelta(hours=2),power_w=200),
    ]
    assert energy_kwh(rows)==0.0
