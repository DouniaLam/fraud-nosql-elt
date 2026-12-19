#!/usr/bin/env bash
set -euo pipefail

MONGO_URI="${MONGO_URI:-mongodb://localhost:27017}"
DB_NAME="${MONGO_DB:-fraud_elt}"

echo "Initialisation des collections et index MongoDB..."
mongosh "${MONGO_URI}" --file schemas/mongodb/init_collections.js

echo "Import des règles initiales (seed_rules.json)..."
mongoimport \
  --uri "${MONGO_URI}" \
  --db "${DB_NAME}" \
  --collection rules \
  --file schemas/mongodb/seed_rules.json \
  --jsonArray \
  --mode upsert \
  --upsertFields rule_id