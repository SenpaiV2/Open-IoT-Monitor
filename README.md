# OpenIoT Monitor

An intermediate, open-source IoT monitoring starter platform. It provides a REST API, SQLite persistence, a browser dashboard, simulated telemetry, device management, threshold alerts, and basic energy estimates.

## Features
- Register and manage IoT devices.
- Ingest temperature, humidity, power, and voltage readings over REST.
- View recent telemetry and summary statistics.
- Estimate energy consumption in kWh from power readings.
- Configure per-device temperature and power thresholds.
- Run a simulator so the dashboard works without physical hardware.
- Optional MQTT bridge scaffold for ESP32 / MQTT integration.

## Architecture
- **API:** FastAPI + SQLAlchemy
- **Database:** SQLite by default (easy to switch to PostgreSQL)
- **Dashboard:** HTML, CSS, vanilla JavaScript, Chart.js
- **Telemetry:** REST endpoint; optional MQTT subscriber example
- **Tests:** pytest

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open:
- Dashboard: http://127.0.0.1:8000
- Interactive API docs: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/health

Seed sample devices and readings in another terminal:

```bash
python scripts/seed_demo.py
```

Run continuous simulated telemetry:

```bash
python scripts/simulate_telemetry.py
```

## API overview

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| GET/POST | `/api/devices` | List / register devices |
| GET/PATCH/DELETE | `/api/devices/{device_id}` | Read / update / remove a device |
| POST | `/api/telemetry` | Ingest a telemetry reading |
| GET | `/api/devices/{device_id}/telemetry` | Recent readings |
| GET | `/api/summary` | Dashboard metrics |
| GET | `/api/alerts` | Recent threshold alerts |

Example telemetry payload:

```json
{
  "device_id": "esp32-lab-01",
  "temperature": 27.4,
  "humidity": 58.0,
  "power_w": 42.5,
  "voltage_v": 230.0
}
```

## Connect an ESP32
Send a JSON POST request to `/api/telemetry` from the ESP32 using its Wi-Fi connection. The `device_id` must first be registered using `/api/devices`. See `examples/esp32_http_example.ino` for a minimal Arduino-style sketch.

## Optional MQTT
Install `paho-mqtt`, run an MQTT broker, and configure `MQTT_BROKER`, `MQTT_PORT`, and `MQTT_TOPIC` environment variables. Then run:

```bash
python scripts/mqtt_bridge.py
```

Expected MQTT JSON payload is the same as the REST telemetry payload.

## Configuration
- `DATABASE_URL`: SQLAlchemy database URL (default `sqlite:///./openiot.db`)
- `ALERT_TEMPERATURE_C`: fallback temperature threshold (default `40`)
- `ALERT_POWER_W`: fallback power threshold (default `1500`)
- `MQTT_BROKER`, `MQTT_PORT`, `MQTT_TOPIC`: optional MQTT bridge settings

## Development and tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Energy estimate
Energy is approximated by integrating consecutive power readings using the trapezoidal rule. It is a monitoring estimate, not a certified billing meter. Readings with gaps longer than 30 minutes are ignored to avoid misleading estimates.

## Roadmap
- User authentication and role-based access.
- PostgreSQL deployment and migrations.
- MQTT authentication, TLS, and message validation.
- Device heartbeat / offline detection.
- Export reports to CSV.
- More robust energy integration and configurable sampling intervals.

## Security note
This starter project is intended for local development and learning. Before public deployment, add authentication, authorization, rate limiting, HTTPS, secrets management, input limits, and MQTT broker security.
