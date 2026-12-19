USE fraud_elt;

CREATE TABLE IF NOT EXISTS auth_by_user (
  user_id text,
  event_time timestamp,
  event_id uuid,
  ip text,
  asn text,
  user_agent text,
  mfa_status text,
  result text,
  geo_country text,
  geo_city text,
  geo_lat double,
  geo_lon double,
  ingest_time timestamp,
  source text,
  scenario text,
  is_fraud boolean,
  PRIMARY KEY ((user_id), event_time, event_id)
) WITH CLUSTERING ORDER BY (event_time DESC, event_id ASC);