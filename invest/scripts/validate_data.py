#!/usr/bin/env python3
"""校验 quotes / intraday / event JSON 是否符合 schema（A 股 + 港股）。"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

try:
    import jsonschema
except ImportError as exc:
    raise SystemExit("请先安装: pip install jsonschema") from exc

ROOT = Path(__file__).resolve().parents[1]
SCHEMA_DIR = ROOT / "data" / "schemas"


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def validate_one(data_file: Path, schema_file: Path) -> bool:
    try:
        data = load_json(data_file)
        schema = load_json(schema_file)
        jsonschema.validate(instance=data, schema=schema)
        print(f"OK: {data_file.name} <- {schema_file.name}")
        return True
    except jsonschema.ValidationError as e:
        print(f"FAIL: {data_file.name} <- {schema_file.name}")
        print(f"  {e.message}")
        return False
    except FileNotFoundError:
        print(f"SKIP: {data_file} not found")
        return True


def find_latest(pattern: str) -> Path | None:
    files = sorted(ROOT.glob(pattern))
    return files[-1] if files else None


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD")
    parser.add_argument("--intraday-hhmm", help="HHMM，可选")
    args = parser.parse_args()

    date = args.date
    ok = True

    if date:
        q = ROOT / "data" / "normalized" / "quotes" / f"quotes_daily_{date}.json"
        if args.intraday_hhmm:
            iq = ROOT / "data" / "normalized" / "intraday" / f"intraday_snapshot_{date}-{args.intraday_hhmm}.json"
        else:
            iq = find_latest(f"data/normalized/intraday/intraday_snapshot_{date}-*.json")
        event_files = sorted((ROOT / "data" / "normalized" / "events").glob(f"event_{date}-*.json"))
        ev = event_files[0] if event_files else None
    else:
        q = find_latest("data/normalized/quotes/quotes_daily_*.json")
        iq = find_latest("data/normalized/intraday/intraday_snapshot_*.json")
        event_files = sorted((ROOT / "data" / "normalized" / "events").glob("event_*-*.json"))
        ev = event_files[-1] if event_files else None

    if q:
        ok = validate_one(q, SCHEMA_DIR / "quotes.schema.json") and ok
    else:
        print("SKIP: 未找到 quotes_daily_*.json")

    if iq:
        ok = validate_one(iq, SCHEMA_DIR / "intraday-quote.schema.json") and ok
    else:
        print("SKIP: 未找到 intraday_snapshot_*.json")

    if ev:
        ok = validate_one(ev, SCHEMA_DIR / "event.schema.json") and ok
    else:
        print("SKIP: 未找到 event_*.json，跳过 event schema 校验")

    if not ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
