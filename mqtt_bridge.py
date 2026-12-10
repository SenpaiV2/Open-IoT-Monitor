\"\"\"Optional MQTT-to-REST bridge. Requires paho-mqtt and a reachable broker.\"\"\"
import json, os, urllib.request
import paho.mqtt.client as mqtt

BROKER=os.getenv("MQTT_BROKER","localhost")
PORT=int(os.getenv("MQTT_PORT","1883"))
TOPIC=os.getenv("MQTT_TOPIC","openiot/telemetry/+")
API=os.getenv("OPENIOT_API","http://127.0.0.1:8000/api/telemetry")

def on_message(client, userdata, message):
    try:
        payload=json.loads(message.payload.decode("utf-8"))
        req=urllib.request.Request(API,data=json.dumps(payload).encode(),
             headers={"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req,timeout=5) as response:
            print("Forwarded MQTT reading:",response.status)
    except Exception as exc:
        print("Rejected MQTT message:",exc)

client=mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_message=on_message
client.connect(BROKER,PORT,60)
client.subscribe(TOPIC)
print(f"Listening on {BROKER}:{PORT} topic {TOPIC}")
client.loop_forever()
