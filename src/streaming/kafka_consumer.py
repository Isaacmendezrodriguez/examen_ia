from __future__ import annotations

import json

from kafka import KafkaConsumer


TOPIC = "iot.raw.vitals"
BOOTSTRAP_SERVERS = "localhost:9092"


def is_valid_event(event: dict) -> bool:
    return (
        50 <= int(event.get("oxigenacion_spo2", 0)) <= 100
        and 30 <= int(event.get("ritmo_cardiaco", 0)) <= 220
        and 30 <= float(event.get("temperatura", 0)) <= 45
    )


def main() -> None:
    consumer = KafkaConsumer(
        TOPIC,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        auto_offset_reset="latest",
        enable_auto_commit=True,
        group_id="aiot-sqlserver-ingest",
        value_deserializer=lambda value: json.loads(value.decode("utf-8")),
    )

    print(f"Consumiendo eventos desde topic '{TOPIC}'...")
    for message in consumer:
        event = message.value
        if not is_valid_event(event):
            print("Evento descartado por rangos invalidos:", event)
            continue

        print("Evento valido:", event)
        # Punto de integracion: aqui se insertaria el evento en SQL Server
        # usando el modulo src.database.connection.create_sqlserver_engine().


if __name__ == "__main__":
    main()
