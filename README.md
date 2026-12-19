# fraud-nosql-elt

Détection de fraude financière et d'anomalies dans les logs d'accès via une architecture NoSQL polyglotte ELT (CSV/API → Kafka/Flume → HDFS, Cassandra, MongoDB → PySpark / Spark Streaming / Spark SQL → Django + React/Vite & Power BI/Tableau).

## Stack cible
- **Sources** : CSV, API (transactions + logs d'authentification)
- **Ingestion** : Apache Kafka (flux continu), Apache Flume (collecte fichiers)
- **Stockage polyglotte** : HDFS (archive brute ELT), Cassandra (historique chronologique), MongoDB (alertes, règles, profils de risque)
- **Traitement** : PySpark, Spark Streaming, Spark SQL
- **Application** : Django + DRF (backend), React + Vite + TypeScript (frontend)
- **BI** : Power BI / Tableau

## Structure rapide
- `schemas/events/` : contrats JSON des événements
- `simulator/generators/` : génération de données synthétiques avec étiquette `is_fraud`
- `spark/` : jobs batch et streaming
- `backend/` : API Django + repositories NoSQL (`pymongo`, `cassandra-driver`)
- `frontend/` : interface analyste
- `bi/` : vues SQL et notes Power BI / Tableau

## Démarrage rapide (générateurs)
```bash
python simulator/generators/transactions.py --count 1000 --fraud-rate 0.05 --out simulator/out/transactions.csv
python simulator/generators/auth_logs.py --count 1000 --fraud-rate 0.05 --out simulator/out/auth_logs.csv
