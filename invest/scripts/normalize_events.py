#!/usr/bin/env python3
"""将 raw events 归一化为 event cards（支持 A 股 + 港股）。

分类规则：关键词匹配 → 影响评估 → workflow 触发判断。
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw" / "events"
OUT_DIR = ROOT / "data" / "normalized" / "events"


def _to_dt_text(v: Any, market_date: str) -> str:
    s = str(v or "").strip()
    if not s:
        return f"{market_date}T00:00:00"
    if "T" not in s and " " in s:
        return s.replace(" ", "T")
    if len(s) == 10 and s.count("-") == 2:
        return s + "T00:00:00"
    return s


def _classify_event(title: str, content: str, market: str) -> dict[str, Any]:
    t = (title or "") + " " + (content or "")

    if any(k in t for k in ["证监会", "监管", "处罚", "立案", "问询函", "调查", "SFC", "做空报告", "沽空"]):
        return {
            "classification": {"type": "regulatory", "severity": "high"},
            "impact": {"horizon": "short-term", "direction": "negative", "confidence": "medium",
                       "logic": "监管/合规事件通常提升风险溢价"},
            "workflow": {"trigger_risk_check": True, "trigger_thesis_update": True},
            "verification": {"status": "pending", "next_check": "监管进展"},
        }

    if any(k in t for k in ["年报", "季报", "业绩", "净利润", "营收", "预增", "预减", "快报",
                             "annual report", "interim", "profit warning"]):
        positive = any(k in t for k in ["增长", "超预期", "新高", "预增", "beat"]) and \
                   not any(k in t for k in ["下滑", "亏损", "预减", "miss"])
        direction = "positive" if positive else "neutral"
        return {
            "classification": {"type": "earnings", "severity": "medium"},
            "impact": {"horizon": "mid-term", "direction": direction, "confidence": "medium",
                       "logic": "业绩信息影响估值锚与预期"},
            "workflow": {"trigger_risk_check": True, "trigger_thesis_update": True},
            "verification": {"status": "pending", "next_check": "下一期业绩/经营数据"},
        }

    if any(k in t for k in ["分红", "派息", "回购", "增持", "buyback", "dividend"]):
        return {
            "classification": {"type": "capital-action", "severity": "low"},
            "impact": {"horizon": "short-term", "direction": "positive", "confidence": "low",
                       "logic": "资本动作偏情绪改善，持续性需验证"},
            "workflow": {"trigger_risk_check": False, "trigger_thesis_update": False},
            "verification": {"status": "pending", "next_check": "后续执行进度"},
        }

    if any(k in t for k in ["政策", "国务院", "工信部", "发改委", "补贴", "关税", "出口管制",
                             "联储", "美联储", "加息", "降息"]):
        return {
            "classification": {"type": "policy", "severity": "medium"},
            "impact": {"horizon": "mid-term", "direction": "neutral", "confidence": "low",
                       "logic": "政策影响需结合细则与执行强度"},
            "workflow": {"trigger_risk_check": True, "trigger_thesis_update": True},
            "verification": {"status": "pending", "next_check": "政策细则与落地节奏"},
        }

    if any(k in t for k in ["签约", "订单", "中标", "定点", "合作", "contract", "partnership"]):
        return {
            "classification": {"type": "business-progress", "severity": "medium"},
            "impact": {"horizon": "mid-term", "direction": "positive", "confidence": "low",
                       "logic": "业务进展有利，但需验证兑现"},
            "workflow": {"trigger_risk_check": False, "trigger_thesis_update": True},
            "verification": {"status": "pending", "next_check": "订单兑现/量产节奏"},
        }

    return {
        "classification": {"type": "news", "severity": "low"},
        "impact": {"horizon": "short-term", "direction": "neutral", "confidence": "low",
                   "logic": "信息含量有限，先观察"},
        "workflow": {"trigger_risk_check": False, "trigger_thesis_update": False},
        "verification": {"status": "pending", "next_check": "补充证据"},
    }


def normalize_one(raw: dict, market_date: str) -> dict:
    rid = raw.get("raw_id", "unknown")
    title = str(raw.get("title", "")).strip()
    content = str(raw.get("content", "")).strip()
    market = raw.get("market", "CN-A")

    cls = _classify_event(title, content, market)

    tags = list(raw.get("tags", []))
    if raw.get("publisher"):
        tags.append(str(raw.get("publisher")))

    notes = None
    if raw.get("ticker_name"):
        notes = f"ticker_name={raw.get('ticker_name')}"

    return {
        "schema_version": "1.0.0",
        "data_type": "event_card",
        "event_id": f"{market_date}-{rid}",
        "event_time": _to_dt_text(raw.get("event_time"), market_date),
        "market_date": market_date,
        "market": market,
        "ingested_at": datetime.now().isoformat(),
        "source": {"name": raw.get("source"), "url": raw.get("link")},
        "classification": cls["classification"],
        "subject": {
            "tickers": raw.get("tickers", []),
            "sectors": [],
            "etfs": [],
        },
        "facts": [title] if title else ["(empty-title)"],
        "impact_assessment": cls["impact"],
        "workflow": cls["workflow"],
        "verification": cls["verification"],
        "tags": list(dict.fromkeys(tags)),
        "notes": notes,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", help="YYYY-MM-DD（默认今天）")
    args = parser.parse_args()

    market_date = args.date or datetime.now().strftime("%Y-%m-%d")
    raw_file = RAW_DIR / f"events_raw_{market_date}.json"
    if not raw_file.exists():
        raise FileNotFoundError(raw_file)

    data = json.loads(raw_file.read_text(encoding="utf-8"))
    items = data.get("items", [])

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    event_files = []
    for raw in items:
        card = normalize_one(raw, market_date)
        fn = f"event_{card['event_id']}.json"
        (OUT_DIR / fn).write_text(json.dumps(card, ensure_ascii=False, indent=2), encoding="utf-8")
        event_files.append(fn)

    index = {
        "market_date": market_date,
        "source_batch_id": data.get("source_batch_id"),
        "event_files": event_files,
    }
    (OUT_DIR / f"events_index_{market_date}.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"normalized events: {len(event_files)}")


if __name__ == "__main__":
    main()
