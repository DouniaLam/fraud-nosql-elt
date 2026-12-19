import argparse
import csv
import json
import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

PROFILES = [
    ("MA", "Casablanca", 33.5731, -7.5898, "AS15802", "105.66."),
    ("FR", "Paris", 48.8566, 2.3522, "AS3215", "90.84."),
    ("GB", "London", 51.5072, -0.1276, "AS2856", "86.12."),
    ("US", "New York", 40.7128, -74.0060, "AS7018", "172.56."),
    ("SG", "Singapore", 1.3521, 103.8198, "AS4660", "119.74."),
]

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) Safari/605.1",
    "MobileApp/4.12 (Android 14)",
]


def generate_auth_logs(count: int = 1000, fraud_rate: float = 0.05, seed: int = 42) -> list[dict]:
    rng = random.Random(seed)
    base_time = datetime.now(timezone.utc) - timedelta(hours=6)
    users = [f"USER_{i:04d}" for i in range(1, 151)]
    rows: list[dict] = []

    for i in range(count):
        user = rng.choice(users)
        country, city, lat, lon, asn, prefix = rng.choice(PROFILES)
        event_dt = base_time + timedelta(seconds=i * 2 + rng.randint(0, 4))
        ingest_dt = event_dt + timedelta(milliseconds=rng.randint(80, 1800))

        is_fraud = rng.random() < fraud_rate
        scenario = None
        result = "SUCCESS" if rng.random() > 0.08 else "FAIL"
        mfa_status = "VERIFIED" if result == "SUCCESS" else "FAILED"
        ip = f"{prefix}{rng.randint(1, 250)}.{rng.randint(1, 250)}"

        if is_fraud:
            scenario = rng.choice(["brute_force", "impossible_travel_auth", "asn_switch"])
            if scenario == "brute_force":
                result = "FAIL"
                mfa_status = "FAILED"
                ip = f"185.220.101.{rng.randint(1, 50)}"
                asn = "AS205100"
            elif scenario == "impossible_travel_auth":
                country, city, lat, lon, asn, prefix = rng.choice(PROFILES[1:])
                ip = f"{prefix}{rng.randint(1, 250)}.{rng.randint(1, 250)}"
                result = "SUCCESS"
                mfa_status = "CHALLENGED"
            elif scenario == "asn_switch":
                asn = "AS9009"
                ip = f"45.134.{rng.randint(1, 250)}.{rng.randint(1, 250)}"
                result = "SUCCESS"
                mfa_status = "NONE"

        rows.append(
            {
                "event_id": str(uuid.uuid4()),
                "user_id": user,
                "ip": ip,
                "asn": asn,
                "user_agent": rng.choice(USER_AGENTS),
                "mfa_status": mfa_status,
                "result": result,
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
    parser = argparse.ArgumentParser(description="Générateur de logs d'authentification synthétiques")
    parser.add_argument("--count", type=int, default=1000)
    parser.add_argument("--fraud-rate", type=float, default=0.05)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", type=Path, default=Path("simulator/out/auth_logs.csv"))
    parser.add_argument("--jsonl-out", type=Path, default=None)
    args = parser.parse_args()

    rows = generate_auth_logs(args.count, args.fraud_rate, args.seed)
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
