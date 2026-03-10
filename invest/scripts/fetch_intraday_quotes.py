#!/usr/bin/env python3
"""拉取盘中快照（A 股 + 港股）并落地 raw 文件。

使用 providers.py 统一适配层，双源交叉验证（A 股）。
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path

from providers import collect_targets, fetch_merged_quotes

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "quotes"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD（默认今天）")
    args = parser.parse_args()

    now = datetime.now()
    market_date = args.date or now.strftime("%Y-%m-%d")
    hhmm = now.strftime("%H%M")

    targets = collect_targets()
    print(f"targets: {len(targets)}")

    results, provider_meta = fetch_merged_quotes(targets)

    items = []
    for qr in results:
        items.append({
            "ticker": qr.ticker,
            "name": qr.name,
            "market": qr.market,
            "asset_type": qr.asset_type,
            "last_price": qr.last_price,
            "prev_close": qr.prev_close,
            "high": qr.high,
            "low": qr.low,
            "volume": qr.volume,
            "turnover": qr.turnover,
            "source": {
                "confidence": qr.confidence,
                "cross_validated": qr.cross_validated,
                "notes": qr.source_notes,
            },
        })

    payload = {
        "snapshot_time": now.isoformat(),
        "market_date": market_date,
        "source_batch_id": f"raw-intraday-{market_date.replace('-', '')}-{hhmm}",
        "provider_meta": provider_meta,
        "items": items,
    }

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / f"intraday_quotes_{market_date}-{hhmm}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"written: {out}")
    print(f"items: {len(items)}")
    print(f"provider_meta: {provider_meta}")


if __name__ == "__main__":
    main()
