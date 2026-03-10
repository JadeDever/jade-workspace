#!/usr/bin/env python3
"""融合 raw quotes + portfolio/watchlist → normalized daily quotes（A 股 + 港股）。"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "quotes"
OUT = ROOT / "data" / "normalized" / "quotes"
CONFIG = ROOT / "config"


def _load_yaml(path: Path) -> dict[str, Any]:
    try:
        import yaml
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        tickers = re.findall(r'ticker:\s*"?([0-9A-Za-z]+)"?', text)
        names = re.findall(r'name:\s*"?([^"\n]+)"?', text)
        markets = re.findall(r'market:\s*"?([^"\n]+)"?', text)
        items = []
        for i, t in enumerate(tickers):
            items.append({
                "ticker": t,
                "name": names[i] if i < len(names) else t,
                "market": markets[i].strip().strip('"') if i < len(markets) else "CN-A",
            })
        return {"_fallback_items": items}


def _collect_maps() -> tuple[set[str], set[str], dict[str, dict[str, Any]]]:
    portfolio = _load_yaml(CONFIG / "portfolio.yaml")
    watchlist = _load_yaml(CONFIG / "watchlist.yaml")

    holdings: set[str] = set()
    holding_meta: dict[str, dict[str, Any]] = {}
    for p in portfolio.get("positions", []) or []:
        t = str(p.get("ticker", "")).strip()
        if t:
            holdings.add(t)
            holding_meta[t] = {
                "sector": p.get("sector"),
                "cost_price": p.get("cost_price"),
                "shares": p.get("shares"),
                "market": p.get("market", "CN-A"),
            }

    watch: set[str] = set()
    for section in ("stocks", "hk_stocks", "etfs"):
        for w in watchlist.get(section, []) or []:
            t = str(w.get("ticker", "")).strip()
            if t:
                watch.add(t)

    return holdings, watch, holding_meta


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD")
    args = parser.parse_args()

    market_date = args.date or datetime.now().strftime("%Y-%m-%d")
    raw_file = RAW / f"quotes_{market_date}.json"
    if not raw_file.exists():
        raise FileNotFoundError(raw_file)
    raw = json.loads(raw_file.read_text(encoding="utf-8"))

    holdings, watch, holding_meta = _collect_maps()

    enriched_items = []
    for it in raw.get("items", []):
        ticker = str(it.get("ticker", "")).strip()
        it["is_holding"] = ticker in holdings
        it["is_watchlist"] = ticker in watch
        it["sector"] = it.get("sector") or holding_meta.get(ticker, {}).get("sector")

        if "signals" not in it:
            it["signals"] = {}
        if "holding_snapshot" not in it:
            meta = holding_meta.get(ticker)
            if meta:
                it["holding_snapshot"] = {
                    "cost_price": meta.get("cost_price"),
                    "shares": meta.get("shares"),
                }
            else:
                it["holding_snapshot"] = None

        enriched_items.append(it)

    payload = {
        "schema_version": "1.0.0",
        "data_type": "quotes_daily",
        "market_date": market_date,
        "generated_at": datetime.now().isoformat(),
        "source_batch_id": f"norm-quotes-{market_date.replace('-', '')}",
        "items": enriched_items,
    }

    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"quotes_daily_{market_date}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"written: {out}")
    print(f"items: {len(enriched_items)}")


if __name__ == "__main__":
    main()
