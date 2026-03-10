#!/usr/bin/env python3
"""抓取事件原始数据（A 股 + 港股 + 宏观）并落地 raw 文件。

使用 providers.py 统一适配层获取事件数据。
"""
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from providers import fetch_all_events

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "events"

MAX_PER_TICKER = int(os.getenv("INVESTOPS_MAX_NEWS_PER_TICKER", "5"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD（默认今天）")
    args = parser.parse_args()

    market_date = args.date or datetime.now().strftime("%Y-%m-%d")
    items = fetch_all_events(market_date, max_per_ticker=MAX_PER_TICKER)

    payload = {
        "market_date": market_date,
        "source_batch_id": f"raw-events-{market_date.replace('-', '')}",
        "items": items,
    }

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / f"events_raw_{market_date}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"written: {out}")
    print(f"total events: {len(items)}")


if __name__ == "__main__":
    main()
