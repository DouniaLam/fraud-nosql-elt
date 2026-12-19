#!/usr/bin/env bash
set -euo pipefail

CQLSH_HOST="${CQLSH_HOST:-localhost}"
CQLSH_PORT="${CQLSH_PORT:-9042}"

FILES=(
  "schemas/cassandra/01_keyspace.cql"
  "schemas/cassandra/02_tx_by_account.cql"
  "schemas/cassandra/03_auth_by_user.cql"
)

for file in "${FILES[@]}"; do
  echo "Application de ${file} sur ${CQLSH_HOST}:${CQLSH_PORT}"
  cqlsh "${CQLSH_HOST}" "${CQLSH_PORT}" -f "${file}"
done