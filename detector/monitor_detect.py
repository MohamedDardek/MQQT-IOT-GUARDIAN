#!/usr/bin/env python3
"""Subscribes to all IoT MQTT topics and flags out-of-range values, rate spikes, and unauthorized topics."""

import json
import os
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from pathlib import Path

import paho.mqtt.client as mqtt

HOST = os.getenv("MQTT_HOST", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1884"))
MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASS = os.getenv("MQTT_PASS")
MQTT_CA_CERT = os.getenv("MQTT_CA_CERT")
LOG_FILE = Path("logs/alerts.jsonl")

THRESHOLDS = {
    "temperature_c": (18.0, 30.0),
    "ph": (6.0, 8.5),
    "dissolved_oxygen": (4.0, 12.0),
}
MAX_MSGS_PER_10S = 15

msg_windows = defaultdict(deque)


def log_alert(alert_type: str, topic: str, details: str):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "type": alert_type,
        "topic": topic,
        "details": details,
    }
    print(f"[ALERT] [{alert_type}] {topic} -> {details}")
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def on_connect(client, userdata, flags, reason_code, properties):
    print(f"[DETECTOR] Connected to {HOST}:{PORT} (rc={reason_code}). Subscribing to iot/#")
    client.subscribe("iot/#")


def on_message(client, userdata, msg):
    topic = msg.topic
    now = time.time()

    window = msg_windows[topic]
    window.append(now)
    while window and now - window[0] > 10:
        window.popleft()
    if len(window) > MAX_MSGS_PER_10S:
        log_alert("TRAFFIC_SPIKE", topic, f"{len(window)} msgs in last 10s")

    if not (topic.startswith("iot/farm/") and topic.endswith("/telemetry")):
        log_alert("UNAUTHORIZED_TOPIC", topic, f"Unexpected payload: {msg.payload.decode(errors='replace')}")
        return

    try:
        data = json.loads(msg.payload.decode("utf-8"))
    except json.JSONDecodeError:
        log_alert("MALFORMED_PAYLOAD", topic, "Invalid JSON payload")
        return

    for metric, (low, high) in THRESHOLDS.items():
        val = data.get(metric)
        if val is not None and not (low <= val <= high):
            log_alert(
                "OUT_OF_RANGE",
                topic,
                f"{metric}={val} (expected {low}..{high}) from {data.get('device_id', 'unknown')}",
            )


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="iot-anomaly-detector")
    client.on_connect = on_connect
    client.on_message = on_message
    if MQTT_USER and MQTT_PASS:
        client.username_pw_set(MQTT_USER, MQTT_PASS)
    if MQTT_CA_CERT:
        client.tls_set(ca_certs=MQTT_CA_CERT)
    client.connect(HOST, PORT, keepalive=60)
    client.loop_forever()


if __name__ == "__main__":
    main()
