#!/usr/bin/env bash
set -euo pipefail

BOOTSTRAP_SERVER="${KAFKA_BOOTSTRAP_SERVER:-localhost:9092}"
PARTITIONS="${KAFKA_PARTITIONS:-3}"
REPLICATION_FACTOR="${KAFKA_REPLICATION_FACTOR:-1}"

TOPICS=(
  "fraud.transactions.raw"
  "fraud.auth_logs.raw"
  "fraud.dlq"
)

for topic in "${TOPICS[@]}"; do
  echo "Création / vérification du topic: ${topic}"
  kafka-topics.sh \
    --bootstrap-server "${BOOTSTRAP_SERVER}" \
    --create \
    --if-not-exists \
    --topic "${topic}" \
    --partitions "${PARTITIONS}" \
    --replication-factor "${REPLICATION_FACTOR}"
done

echo "Topics disponibles :"
kafka-topics.sh --bootstrap-server "${BOOTSTRAP_SERVER}" --list