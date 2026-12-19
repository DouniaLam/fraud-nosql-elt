USE fraud_elt;

CREATE TABLE IF NOT EXISTS tx_by_account (
  account_id text,
  event_time timestamp,
  event_id uuid,
  tx_id text,
  merchant_id text,
  amount double,
  currency text,
  device_fp text,
  geo_country text,
  geo_city text,
  geo_lat double,
  geo_lon double,
  ingest_time timestamp,
  source text,
  scenario text,
  is_fraud boolean,
  PRIMARY KEY ((account_id), event_time, event_id)
) WITH CLUSTERING ORDER BY (event_time DESC, event_id ASC);