#!/usr/bin/env bash
set -euo pipefail

HDFS_BIN="${HDFS_BIN:-hdfs}"

DIRS=(
  "/fraud_elt/raw/transactions"
  "/fraud_elt/raw/auth_logs"
  "/fraud_elt/staging/transactions"
  "/fraud_elt/staging/auth_logs"
  "/fraud_elt/curated/alerts"
  "/fraud_elt/checkpoints"
)

for dir in "${DIRS[@]}"; do
  echo "Création du répertoire HDFS: ${dir}"
  "${HDFS_BIN}" dfs -mkdir -p "${dir}"
done

"${HDFS_BIN}" dfs -ls -R /fraud_elt