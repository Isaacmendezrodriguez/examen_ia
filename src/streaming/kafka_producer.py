from __future__ import annotations

import json
import random
import time
from datetime import datetime, timezone

from kafka import KafkaProducer


TOPIC = "iot.raw.vitals"
BOOTSTRAP_SERVERS = "localhost:9092"


def build_event() -> dict[str, int | float | str]:
    return {
        "id_paciente": random.randint(1, 4),
        "oxigenacion_spo2": random.randint(86, 99),
        "ritmo_cardiaco": random.randint(65, 115),
        "temperatura": round(random.uniform(36.0, 39.2), 1),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def main() -> None:
    producer = KafkaProducer(
        bootstrap_servers=BOOTSTRAP_SERVERS,
        value_serializer=lambda value: json.dumps(value).encode("utf-8"),
    )

    print(f"Publicando eventos en topic '{TOPIC}'...")
    while True:
        event = build_event()
        producer.send(TOPIC, event)
        producer.flush()
        print(event)
        time.sleep(2)


if __name__ == "__main__":
    main()
