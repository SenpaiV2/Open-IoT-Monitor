from datetime import datetime, timedelta, timezone
import random
from app.database import Base, engine, SessionLocal
from app.models import Device, Telemetry

Base.metadata.create_all(bind=engine)
db=SessionLocal()
try:
    devices=[
        ("esp32-lab-01","Lab Environment Sensor","College Lab",38,1200),
        ("esp32-room-02","Room Energy Monitor","Demo Room",40,900),
        ("esp32-workshop-03","Workshop Node","Workshop",42,1500),
    ]
    for did,name,loc,tlim,plim in devices:
        obj=db.query(Device).filter_by(device_id=did).first()
        if not obj:
            obj=Device(device_id=did,name=name,location=loc,temperature_limit=tlim,power_limit=plim)
            db.add(obj)
    db.commit()
    for did,*_ in devices:
        if db.query(Telemetry).filter_by(device_id=did).count()==0:
            for i in range(24):
                db.add(Telemetry(device_id=did,temperature=round(random.uniform(23,35),1),
                    humidity=round(random.uniform(35,70),1),power_w=round(random.uniform(30,650),1),
                    voltage_v=round(random.uniform(218,240),1),
                    recorded_at=datetime.now(timezone.utc)-timedelta(minutes=(23-i)*5)))
    db.commit()
    print("Demo devices and telemetry are ready.")
finally:
    db.close()
