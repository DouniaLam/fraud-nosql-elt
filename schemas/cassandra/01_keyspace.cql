CREATE KEYSPACE IF NOT EXISTS fraud_elt
WITH replication = {
  'class': 'SimpleStrategy',
  'replication_factor': 1
};