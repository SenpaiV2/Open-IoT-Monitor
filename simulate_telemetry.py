import random, time
from datetime import datetime, timezone
import urllib.request, json

API="http://127.0.0.1:8000/api/telemetry"
DEVICES=["esp32-lab-01","esp32-room-02","esp32-workshop-03"]
while True:
    for device_id in DEVICES:
        payload={"device_id":device_id,"temperature":round(random.uniform(22,43),1),
                 "humidity":round(random.uniform(35,75),1),"power_w":round(random.uniform(25,1700),1),
                 "voltage_v":round(random.uniform(218,242),1)}
        req=urllib.request.Request(API,data=json.dumps(payload).encode(),
             headers={"Content-Type":"application/json"},method="POST")
        try:
            with urllib.request.urlopen(req,timeout=5) as response:
                print(response.status, payload)
        except Exception as exc:
            print("Send failed:",exc)
    time.sleep(10)
