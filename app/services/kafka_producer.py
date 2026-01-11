from kafka import KafkaProducer
import json

producer = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)

def publish_transaction(tx: dict):
    producer.send(
        topic="transactions",
        value=tx
    )
    producer.flush()
