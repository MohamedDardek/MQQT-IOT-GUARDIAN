# MQTT-IoT-Guardian 📡🛡️

A containerized **IoT telemetry monitoring and lightweight anomaly detection** lab built with **Eclipse Mosquitto**, **Python (`paho-mqtt`)**, and **Docker Compose**. It secures all broker communication with **TLSv1.3 encryption** and **username/password authentication**, simulates multi-sensor IoT devices, injects realistic faults and unauthorized publishes, and detects anomalies in real time with structured JSON Lines logging.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Docker Network
        Cert["cert-init<br/>(alpine/openssl)"] -. "Generates CA &<br/>Server Certs" .-> Broker(("Eclipse Mosquitto<br/>Broker :8883 (TLSv1.3)"))
        Sim["Sensor Simulator<br/>(sensor_sim.py)"] -- "TLSv1.3 + Auth<br/>iot/farm/*/telemetry" --> Broker
        Sim -. "iot/admin/override<br/>(Unauthorized Topic)" .-> Broker
        Broker -- "TLSv1.3 + Auth<br/>Subscribes: iot/#" --> Det["Anomaly Detector<br/>(monitor_detect.py)"]
    end
    Det -- "Writes JSONL" --> Logs[("logs/alerts.jsonl")]
    Host["External MQTT Client<br/>(localhost:8884 TLS)"] -.-> Broker
```

---

## ✨ Key Features

- **TLSv1.3 Encrypted Transport:** Automatically generates a self-signed CA and broker server certificate on first launch via an `alpine/openssl` init container (`cert-init`).
- **Authenticated Access:** Disables anonymous access (`allow_anonymous false`) and enforces dedicated credentials (`detector_user`, `sim_user`) via `.env` and `mosquitto_passwd`.
- **Unauthorized Topic Detection:** Flags any message published outside the approved topic pattern (`iot/farm/*/telemetry`), such as rogue commands on `iot/admin/override`.
- **Sensor Threshold Validation:** Continuously checks `temperature_c`, `ph`, and `dissolved_oxygen` against safe operating bounds.
- **Traffic Spike / Flood Detection:** Uses a sliding 10-second window per topic to catch abnormal burst rates (`> 15 msgs / 10s`).
- **Malformed Payload Resilience:** Catches invalid JSON payloads and logs an alert without crashing the subscriber loop.
- **Zero-Conflict Port Mapping:** Exposes Mosquitto TLS on host port `8884` (`8884:8883`).

---

## 📁 Project Structure

```text
MQQT-IOT-GUARDIAN/
├── docker-compose.yml        # Orchestrates cert-init, broker, detector, and simulator
├── .env                      # Local MQTT credentials (ignored by Git)
├── certs/
│   └── generate_certs.sh     # Generates CA and broker TLS certs (keys/certs ignored by Git)
├── mosquitto/
│   └── mosquitto.conf        # Mosquitto TLSv1.3 & auth configuration
├── simulator/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── sensor_sim.py         # Publishes telemetry & injects anomalies every 10th tick
├── detector/
│   ├── Dockerfile
│   ├── requirements.txt
│   └── monitor_detect.py     # Subscribes to iot/#, runs rules, logs alerts
├── .gitignore
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (or Docker Engine + Docker Compose v2)

### 1. Clone & Configure Credentials
```bash
git clone https://github.com/MohamedDardek/MQQT-IOT-GUARDIAN.git
cd MQQT-IOT-GUARDIAN
```

Create a `.env` file in the root directory (never commit this file to Git):
```env
MQTT_DETECTOR_USER=detector_user
MQTT_DETECTOR_PASS=YourStrongDetectorPass!
MQTT_SIM_USER=sim_user
MQTT_SIM_PASS=YourStrongSimPass!
```

### 2. Launch the Lab
```bash
docker compose up --build
```

### 3. Sample Console Output
```text
iot-cert-init         | [CERTS] Generating CA and broker server certificates...
iot-cert-init         | [CERTS] Done!
iot-mqtt-broker       | Opening ipv4 listen socket on port 8883.
iot-mqtt-broker       | New client connected from 172.20.0.3:43455 as iot-anomaly-detector (p4, c1, k60, u'detector_user').
iot-mqtt-broker       | Client iot-anomaly-detector negotiated TLSv1.3 cipher TLS_AES_256_GCM_SHA384
iot-anomaly-detector  | [DETECTOR] Connected to broker:8883 (rc=Success). Subscribing to iot/#
iot-sensor-simulator  | [SIM] Connected to MQTT broker at broker:8883 (anomaly_mode=True)
iot-sensor-simulator  | [SIM] Injecting UNAUTHORIZED TOPIC on iot/admin/override: {'cmd': 'REBOOT_ALL', 'source': 'unknown-node-99'}
iot-anomaly-detector  | [ALERT] [UNAUTHORIZED_TOPIC] iot/admin/override -> Unexpected payload: {"cmd": "REBOOT_ALL", "source": "unknown-node-99"}
```

### 4. Stop the Lab
```bash
docker compose down
```

---

## ⚙️ Detection Thresholds & Config

| Metric / Rule | Default | Description |
| :--- | :--- | :--- |
| `temperature_c` | `18.0` – `30.0` °C | Safe water/environment temperature range |
| `ph` | `6.0` – `8.5` | Acceptable pH operating window |
| `dissolved_oxygen` | `4.0` – `12.0` mg/L | Minimum/maximum dissolved oxygen bounds |
| `MAX_MSGS_PER_10S` | `15` | Rate-limit threshold per topic over a 10s sliding window |
| `ANOMALY_MODE` | `true` | Set to `false` in `docker-compose.yml` for normal-only traffic |

Alerts are persisted on the host at `logs/alerts.jsonl` (ignored by Git via `.gitignore`).

---

## 🛠️ Roadmap

- [x] Add TLSv1.3 encryption and username/password authentication to Mosquitto
- [ ] Add a lightweight web dashboard (Flask/WebSockets) for live alert visualization
- [ ] Add Prometheus/Grafana metrics export for throughput and alert counts

---

## 👤 Author

**Mohamed Dardek** — 5th-Year Network Engineering Student  
[GitHub](https://github.com/MohamedDardek)