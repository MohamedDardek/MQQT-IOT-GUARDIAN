# mqtt-iot-guardian

Containerized **MQTT IoT monitoring and lightweight anomaly detection** lab built with **Eclipse Mosquitto**, **Python**, and **Docker Compose**.

## Architecture

```mermaid
flowchart LR
    Sim[Sensor Simulator] -- "iot/farm/*/telemetry" --> Broker((Mosquitto Broker))
    Sim -. "Anomaly / Unauthorized Topic" .-> Broker
    Broker -- "iot/#" --> Det[Anomaly Detector]
    Det --> Logs[(logs/alerts.jsonl)]