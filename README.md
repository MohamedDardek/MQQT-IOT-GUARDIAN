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
