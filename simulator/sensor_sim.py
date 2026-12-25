#!/usr/bin/env python3
"""Simulates IoT aquaculture/environmental sensors publishing over MQTT."""

import json
import os
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

HOST = os.getenv("MQTT_HOST", "localhost")
PORT = int(os.getenv("MQTT_PORT", "1884"))
MQTT_USER = os.getenv("MQTT_USER")
MQTT_PASS = os.getenv("MQTT_PASS")
MQTT_CA_CERT = os.getenv("MQTT_CA_CERT")
ANOMALY_MODE = os.getenv("ANOMALY_MODE", "true").lower() == "true"

DEVICES = ["sensor-tank-01", "sensor-tank-02"]


def make_payload(device_id: str, anomalous: bool = False) -> dict:
    if anomalous:
        return {
            "device_id": device_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "temperature_c": round(random.uniform(36.0, 44.0), 2),
            "ph": round(random.uniform(4.2, 5.1), 2),
            "dissolved_oxygen": round(random.uniform(1.0, 2.2), 2),
        }
    return {
        "device_id": device_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature_c": round(random.uniform(22.0, 26.5), 2),
        "ph": round(random.uniform(6.8, 7.6), 2),
        "dissolved_oxygen": round(random.uniform(6.5, 8.5), 2),
    }


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id="iot-sim-pub")
    if MQTT_USER and MQTT_PASS:
        client.username_pw_set(MQTT_USER, MQTT_PASS)
    if MQTT_CA_CERT:
        client.tls_set(ca_certs=MQTT_CA_CERT)
    client.connect(HOST, PORT, keepalive=60)
    client.loop_start()
    print(f"[SIM] Connected to MQTT broker at {HOST}:{PORT} (anomaly_mode={ANOMALY_MODE})")

    tick = 0
    try:
        while True:
            tick += 1
            device = random.choice(DEVICES)

            if ANOMALY_MODE and tick % 10 == 0:
                if random.random() < 0.5:
                    topic = f"iot/farm/{device}/telemetry"
                    payload = make_payload(device, anomalous=True)
                    print(f"[SIM] Injecting RANGE ANOMALY on {topic}: {payload}")
                    client.publish(topic, json.dumps(payload), qos=1)
                else:
                    topic = "iot/admin/override"
                    payload = {"cmd": "REBOOT_ALL", "source": "unknown-node-99"}
                    print(f"[SIM] Injecting UNAUTHORIZED TOPIC on {topic}: {payload}")
                    client.publish(topic, json.dumps(payload), qos=1)
            else:
                topic = f"iot/farm/{device}/telemetry"
                payload = make_payload(device, anomalous=False)
                client.publish(topic, json.dumps(payload), qos=0)
                print(f"[SIM] Published normal telemetry -> {topic}")

            time.sleep(2)
    except KeyboardInterrupt:
        print("\n[SIM] Stopping simulator...")
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    main()
