import argparse
import csv
import json
import sys
import time
from pathlib import Path

from kafka import KafkaProducer


def publish_csv(
    producer: KafkaProducer,
    csv_path: Path,
    topic: str,
    dlq_topic: str,
    key_field: str,
    delay: float = 0.0,
) -> tuple[int, int]:
    sent = 0
    failed = 0

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2):
            try:
                key_val = (row.get(key_field) or "").strip()
                if not key_val:
                    raise ValueError(f"Champ clé manquant: {key_field}")

                payload = dict(row)
                payload["_row_num"] = row_num
                payload["_source_file"] = csv_path.name

                key_bytes = key_val.encode("utf-8")
                producer.send(topic, key=key_bytes, value=payload).get(timeout=10)
                sent += 1

                if delay > 0:
                    time.sleep(delay)
            except Exception as exc:
                failed += 1
                dlq_payload = {
                    "error": str(exc),
                    "source_file": csv_path.name,
                    "row_num": row_num,
                    "raw_row": row,
                }
                producer.send(dlq_topic, value=dlq_payload).get(timeout=10)

    producer.flush()
    return sent, failed


def main() -> int:
    parser = argparse.ArgumentParser(description="Producteur Kafka CSV -> topics bruts")
    parser.add_argument("--bootstrap", default="localhost:9092")
    parser.add_argument("--tx-csv", type=Path, default=Path("simulator/out/transactions.csv"))
    parser.add_argument("--auth-csv", type=Path, default=Path("simulator/out/auth_logs.csv"))
    parser.add_argument("--tx-topic", default="fraud.transactions.raw")
    parser.add_argument("--auth-topic", default="fraud.auth_logs.raw")
    parser.add_argument("--dlq-topic", default="fraud.dlq")
    parser.add_argument("--delay", type=float, default=0.0, help="Pause en secondes entre 2 messages")
    args = parser.parse_args()

    producer = KafkaProducer(
        bootstrap_servers=args.bootstrap,
        value_serializer=lambda v: json.dumps(v, ensure_ascii=False).encode("utf-8"),
        api_version=(3, 8, 0),
        acks="all",
        retries=3,
    )

    try:
        tx_sent, tx_failed = publish_csv(
            producer, args.tx_csv, args.tx_topic, args.dlq_topic, "account_id", args.delay
        )
        auth_sent, auth_failed = publish_csv(
            producer, args.auth_csv, args.auth_topic, args.dlq_topic, "user_id", args.delay
        )
    finally:
        producer.close()

    print(f"Transactions -> envoyées: {tx_sent}, DLQ: {tx_failed}")
    print(f"Auth logs    -> envoyées: {auth_sent}, DLQ: {auth_failed}")
    return 0


if __name__ == "__main__":
    sys.exit(main())