#!/usr/bin/env python3
"""融合 raw intraday + portfolio/watchlist/rules → normalized intraday（A 股 + 港股）。"""
from __future__ import annotations

import argparse
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "quotes"
OUT = ROOT / "data" / "normalized" / "intraday"
CONFIG = ROOT / "config"


def _load_yaml(path: Path) -> dict[str, Any]:
    try:
        import yaml
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        out: dict[str, Any] = {}
        for key, pattern in [
            ("hard_stop_loss_pct", r"hard_stop_loss_pct:\s*([-0-9.]+)"),
            ("intraday_alert_change_pct", r"intraday_alert_change_pct:\s*([-0-9.]+)"),
        ]:
            m = re.search(pattern, text)
            if m:
                out[key] = float(m.group(1))
        return out


def _find_raw_file(date: str, hhmm: str | None) -> Path:
    if hhmm:
        target = RAW / f"intraday_quotes_{date}-{hhmm}.json"
        if not target.exists():
            raise FileNotFoundError(target)
        return target
    files = sorted(RAW.glob(f"intraday_quotes_{date}-*.json"))
    if not files:
        raise FileNotFoundError(f"no intraday raw file for {date}")
    return files[-1]


def _collect_maps() -> tuple[set[str], set[str], dict[str, dict[str, Any]]]:
    portfolio = _load_yaml(CONFIG / "portfolio.yaml")
    watchlist = _load_yaml(CONFIG / "watchlist.yaml")

    holdings: set[str] = set()
    holding_meta: dict[str, dict[str, Any]] = {}
    for p in portfolio.get("positions", []) or []:
        t = str(p.get("ticker", "")).strip()
        if not t:
            continue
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


def _safe_num(v: Any) -> float | None:
    try:
        return float(v)
    except Exception:
        return None


def _calc_change(last_price: float | None, prev_close: float | None) -> tuple[float | None, float | None]:
    if last_price is None or prev_close is None or prev_close == 0:
        return None, None
    ch = round(last_price - prev_close, 4)
    ch_pct = round(ch / prev_close, 6)
    return ch, ch_pct


def _build_item(
    raw_item: dict[str, Any],
    holdings: set[str],
    watch: set[str],
    holding_meta: dict[str, dict[str, Any]],
    rules: dict[str, Any],
) -> dict[str, Any]:
    ticker = str(raw_item.get("ticker", "")).strip()
    market = raw_item.get("market", "CN-A")
    last_price = _safe_num(raw_item.get("last_price"))
    prev_close = _safe_num(raw_item.get("prev_close"))
    high = _safe_num(raw_item.get("high"))
    low = _safe_num(raw_item.get("low"))
    volume = _safe_num(raw_item.get("volume"))
    turnover = _safe_num(raw_item.get("turnover"))

    change, change_pct = _calc_change(last_price, prev_close)

    cost_price = _safe_num(holding_meta.get(ticker, {}).get("cost_price"))
    hard_stop_loss_pct = _safe_num(rules.get("hard_stop_loss_pct"))
    abnormal_intraday_pct = _safe_num(rules.get("intraday_alert_change_pct"))

    hit_hard_stop_loss = False
    if ticker in holdings and cost_price and hard_stop_loss_pct is not None and last_price is not None:
        pnl_pct = (last_price - cost_price) / cost_price
        hit_hard_stop_loss = pnl_pct <= hard_stop_loss_pct

    abnormal_intraday_move = False
    if change_pct is not None and abnormal_intraday_pct is not None:
        abnormal_intraday_move = abs(change_pct) >= abnormal_intraday_pct

    hit_profit_retrace = False
    trigger_review = bool(hit_hard_stop_loss or abnormal_intraday_move or hit_profit_retrace)

    return {
        "ticker": ticker,
        "name": raw_item.get("name", ticker),
        "market": market,
        "asset_type": raw_item.get("asset_type", "stock"),
        "last_price": last_price,
        "prev_close": prev_close,
        "change": change,
        "change_pct": change_pct,
        "high": high,
        "low": low,
        "volume": volume,
        "turnover": turnover,
        "is_holding": ticker in holdings,
        "is_watchlist": ticker in watch,
        "sector": holding_meta.get(ticker, {}).get("sector"),
        "signals": {
            "abnormal_intraday_move": abnormal_intraday_move,
            "hit_hard_stop_loss": hit_hard_stop_loss,
            "hit_profit_retrace": hit_profit_retrace,
            "trigger_review": trigger_review,
        },
        "source": {"raw_file": raw_item.get("_raw_file")},
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD")
    parser.add_argument("--hhmm", help="HHMM")
    args = parser.parse_args()

    now = datetime.now()
    market_date = args.date or now.strftime("%Y-%m-%d")

    raw_file = _find_raw_file(market_date, args.hhmm)
    raw = json.loads(raw_file.read_text(encoding="utf-8"))

    holdings, watch, holding_meta = _collect_maps()
    rules = _load_yaml(CONFIG / "rules.yaml")

    items = []
    for it in raw.get("items", []):
        obj = dict(it)
        obj["_raw_file"] = raw_file.name
        items.append(_build_item(obj, holdings, watch, holding_meta, rules))

    snapshot_time = raw.get("snapshot_time") or now.isoformat()
    hhmm = datetime.fromisoformat(snapshot_time).strftime("%H%M") if "T" in str(snapshot_time) else now.strftime("%H%M")

    payload = {
        "schema_version": "1.0.0",
        "data_type": "quotes_intraday",
        "snapshot_time": snapshot_time,
        "market_date": market_date,
        "source_batch_id": f"norm-intraday-{market_date.replace('-', '')}-{hhmm}",
        "items": items,
    }

    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"intraday_snapshot_{market_date}-{hhmm}.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"written: {out}")
    print(f"items: {len(items)}")


if __name__ == "__main__":
    main()
