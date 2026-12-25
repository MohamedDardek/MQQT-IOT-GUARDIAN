# MQTT-IoT-Guardian 📡🛡️

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat&logo=docker&logoColor=white)](https://www.docker.com/)
[![Eclipse Mosquitto](https://img.shields.io/badge/Broker-Eclipse%20Mosquitto%202-3C5280?style=flat)](https://mosquitto.org/)
[![MQTT](https://img.shields.io/badge/Protocol-MQTT%20v3.1.1%20%2F%20v5-660066?style=flat)](https://mqtt.org/)

A containerized **IoT telemetry monitoring and lightweight anomaly detection** lab built with **Eclipse Mosquitto**, **Python (`paho-mqtt`)**, and **Docker Compose**. It simulates multi-sensor IoT devices, injects realistic faults and unauthorized publishes, and detects anomalies in real time with structured JSON Lines logging.

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Docker Network
        Sim["Sensor Simulator<br/>(sensor_sim.py)"] -- "iot/farm/*/telemetry<br/>(Normal & Range Anomalies)" --> Broker(("Eclipse Mosquitto<br/>Broker :1883"))
        Sim -. "iot/admin/override<br/>(Unauthorized Topic)" .-> Broker
        Broker -- "Subscribes: iot/#" --> Det["Anomaly Detector<br/>(monitor_detect.py)"]
    end
    Det -- "Writes JSONL" --> Logs[("logs/alerts.jsonl")]
    Host["External MQTT Client<br/>(localhost:1884)"] -.-> Broker
```

---

## ✨ Key Features

- **Unauthorized Topic Detection:** Flags any message published outside the approved topic pattern (`iot/farm/*/telemetry`), such as rogue commands on `iot/admin/override`.
- **Sensor Threshold Validation:** Continuously checks `temperature_c`, `ph`, and `dissolved_oxygen` against safe operating bounds.
- **Traffic Spike / Flood Detection:** Uses a sliding 10-second window per topic to catch abnormal burst rates (`> 15 msgs / 10s`).
- **Malformed Payload Resilience:** Catches invalid JSON payloads and logs an alert without crashing the subscriber loop.
- **Zero-Conflict Port Mapping:** Exposes Mosquitto on host port `1884` (`1884:1883`) to avoid clashing with any local Mosquitto service.

---

## 📁 Project Structure

```text
MQQT-IOT-GUARDIAN/
├── docker-compose.yml        # Orchestrates broker, detector, and simulator
├── mosquitto/
│   └── mosquitto.conf        # Mosquitto broker configuration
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

### 1. Clone & Launch
```bash
git clone https://github.com/MohamedDardek/MQQT-IOT-GUARDIAN.git
cd MQQT-IOT-GUARDIAN
docker compose up --build
```

### 2. Sample Console Output
```text
iot-mqtt-broker       | Opening ipv4 listen socket on port 1883.
iot-anomaly-detector  | [DETECTOR] Connected to broker:1883 (rc=Success). Subscribing to iot/#
iot-sensor-simulator  | [SIM] Connected to MQTT broker at broker:1883 (anomaly_mode=True)
iot-sensor-simulator  | [SIM] Published normal telemetry -> iot/farm/sensor-tank-01/telemetry
iot-sensor-simulator  | [SIM] Injecting UNAUTHORIZED TOPIC on iot/admin/override: {'cmd': 'REBOOT_ALL', 'source': 'unknown-node-99'}
iot-anomaly-detector  | [ALERT] [UNAUTHORIZED_TOPIC] iot/admin/override -> Unexpected payload: {"cmd": "REBOOT_ALL", "source": "unknown-node-99"}
```

### 3. Stop the Lab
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
- [ ] Add TLS/SSL encryption and username/password authentication to Mosquitto
- [ ] Add a lightweight web dashboard (Flask/WebSockets) for live alert visualization
- [ ] Add Prometheus/Grafana metrics export for throughput and alert counts

---

## 👤 Author
**Mohamed Dardek** — 5th-Year Network Engineering Student  
[GitHub](https://github.com/MohamedDardek)