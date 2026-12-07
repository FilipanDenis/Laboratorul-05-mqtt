import json
import random
import time

import paho.mqtt.client as mqtt


BROKER = "broker.hivemq.com"
PORT = 1883
TOPIC_BASE = "facultate/iot/demo/senzor"


def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code.is_failure:
        print(f"Conexiune refuzată: {reason_code}", flush=True)
    else:
        print("Conectat la brokerul MQTT.", flush=True)


def publish_reading(client, room, temperature_range, humidity_range):
    reading = {
        "senzor_id": room,
        "temperatura": round(random.uniform(*temperature_range), 1),
        "umiditate": round(random.uniform(*humidity_range), 1),
        "timestamp": int(time.time()),
    }
    topic = f"{TOPIC_BASE}/{room.lower()}"
    payload = json.dumps(reading)
    result = client.publish(topic, payload)
    if result.rc == mqtt.MQTT_ERR_SUCCESS:
        result.wait_for_publish(timeout=5)
        if result.is_published():
            print(f"[Trimis -> {room}] {payload}", flush=True)


def main():
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    client.on_connect = on_connect
    print(f"Conectare la {BROKER}:{PORT}...", flush=True)
    client.connect(BROKER, PORT, keepalive=60)
    client.loop_start()
    try:
        while True:
            if client.is_connected():
                publish_reading(client, "Living", (20, 25), (40, 60))
                publish_reading(client, "Sera", (28, 35), (70, 90))
                time.sleep(5)
            else:
                time.sleep(0.2)
    except KeyboardInterrupt:
        print("\nOprire simulare.")
    finally:
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
