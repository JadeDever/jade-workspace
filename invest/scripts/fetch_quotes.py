#!/usr/bin/env python3
"""拉取日频行情（A 股 + 港股）并落地 raw 文件。

使用 providers.py 统一适配层获取行情数据。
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

    market_date = args.date or datetime.now().strftime("%Y-%m-%d")
    targets = collect_targets()
    print(f"targets: {len(targets)}")

    results, provider_meta = fetch_merged_quotes(targets)

    items = []
    for qr in results:
        change = None
        change_pct = None
        if qr.last_price is not None and qr.prev_close is not None and qr.prev_close > 0:
            change = round(qr.last_price - qr.prev_close, 4)
            change_pct = round(change / qr.prev_close, 6)

        items.append({
            "ticker": qr.ticker,
            "name": qr.name,
            "market": qr.market,
            "asset_type": qr.asset_type,
            "last_price": qr.last_price,
            "prev_close": qr.prev_close,
            "change": change,
            "change_pct": change_pct,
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
        "market_date": market_date,
        "source_batch_id": f"raw-quotes-{market_date.replace('-', '')}",
        "provider_meta": provider_meta,
        "items": items,
    }

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / f"quotes_{market_date}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"written: {out}")
    print(f"items: {len(items)}")


if __name__ == "__main__":
    main()
