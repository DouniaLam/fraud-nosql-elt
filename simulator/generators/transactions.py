import argparse
import csv
import json
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

CITIES = [
    ("MA", "Casablanca", 33.5731, -7.5898, "AS15802"),
    ("FR", "Paris", 48.8566, 2.3522, "AS3215"),
    ("GB", "London", 51.5072, -0.1276, "AS2856"),
    ("US", "New York", 40.7128, -74.0060, "AS7018"),
    ("SG", "Singapore", 1.3521, 103.8198, "AS4660"),
]


def generate_transactions(count: int = 1000, fraud_rate: float = 0.05, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    base_time = datetime.now(timezone.utc) - timedelta(hours=6)
    accounts = [f"ACC_{i:04d}" for i in range(1, 151)]
    merchants = [f"MERCH_{i:03d}" for i in range(1, 41)]
    shared_mule_devices = ["DEV_MULE_01", "DEV_MULE_02"]
    rows: list[dict] = []

    for i in range(count):
        acc = rng.choice(accounts)
        country, city, lat, lon, _ = rng.choice(CITIES)
        event_dt = base_time + timedelta(seconds=i * 2 + rng.randint(0, 5))
        ingest_dt = event_dt + timedelta(milliseconds=rng.randint(120, 2500))

        is_fraud = rng.random() < fraud_rate
        scenario = None
        amount = round(rng.uniform(8.0, 280.0), 2)
        device_fp = f"DEV_{abs(hash((acc, country))) % 9000 + 1000}"

        if is_fraud:
            scenario = rng.choice(["amount_spike", "mule_device", "impossible_travel_tx"])
            if scenario == "amount_spike":
                amount = round(rng.uniform(2500.0, 9500.0), 2)
            elif scenario == "mule_device":
                device_fp = rng.choice(shared_mule_devices)
                amount = round(rng.uniform(700.0, 2400.0), 2)
            elif scenario == "impossible_travel_tx":
                country, city, lat, lon, _ = rng.choice(CITIES[1:])
                amount = round(rng.uniform(450.0, 1800.0), 2)

        rows.append(
            {
                "event_id": str(uuid.uuid4()),
                "tx_id": f"TX_{uuid.uuid4().hex[:12]}",
                "account_id": acc,
                "merchant_id": rng.choice(merchants),
                "amount": amount,
                "currency": "EUR" if country in ("FR",) else ("USD" if country == "US" else "MAD"),
                "device_fp": device_fp,
                "geo_country": country,
                "geo_city": city,
                "geo_lat": lat,
                "geo_lon": lon,
                "event_time": event_dt.isoformat(),
                "ingest_time": ingest_dt.isoformat(),
                "source": "csv",
                "scenario": scenario or "",
                "is_fraud": is_fraud,
            }
        )
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Générateur de transactions synthétiques")
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--fraud-rate", type=float, default=0.05)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("simulator/out/transactions.csv"))
    parser.add_argument("--jsonl-out", type=Path, default=None)
    args = parser.parse_args()

    rows = generate_transactions(args.count, args.fraud_rate, args.seed)
    args.out.parent.mkdir(parents=True, exist_ok=True)

    with args.out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    if args.jsonl_out:
        args.jsonl_out.parent.mkdir(parents=True, exist_ok=True)
        with args.jsonl_out.open("w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    main()
