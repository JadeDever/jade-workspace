#!/usr/bin/env python3
"""风控引擎：结合价格与事件触发，输出红黄绿风险分层报告（A 股 + 港股）。"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class RiskSignal:
    level: str  # RED / YELLOW / GREEN
    code: str
    market: str
    message: str
    action: str


def _load_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _load_yaml(path: Path) -> dict[str, Any]:
    try:
        import yaml
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}


def _latest_intraday(date: str) -> dict[str, Any] | None:
    files = sorted((ROOT / "data" / "normalized" / "intraday").glob(f"intraday_snapshot_{date}-*.json"))
    if not files:
        return None
    return _load_json(files[-1])


def evaluate_portfolio(
    portfolio: dict[str, Any],
    rules: dict[str, Any],
    intraday: dict[str, Any] | None,
    event_trigger_report: str | None,
) -> list[RiskSignal]:
    signals: list[RiskSignal] = []
    hk_rules = rules.get("hk_rules", {})

    if intraday:
        for it in intraday.get("items", []):
            if not it.get("is_holding"):
                continue
            t = it.get("ticker")
            n = it.get("name", t)
            m = it.get("market", "CN-A")
            s = it.get("signals", {})

            if s.get("hit_hard_stop_loss"):
                signals.append(RiskSignal(
                    level="RED", code="HARD_STOP", market=m,
                    message=f"{t} {n} 触发硬止损信号",
                    action="执行减仓/退出预案，并复核仓位纪律",
                ))
            elif s.get("abnormal_intraday_move"):
                signals.append(RiskSignal(
                    level="YELLOW", code="INTRADAY_ABNORMAL", market=m,
                    message=f"{t} {n} 盘中波动异常",
                    action="提高监控频率，等待下一快照确认",
                ))

            if m == "HK" and hk_rules.get("no_price_limit"):
                change_pct = it.get("change_pct")
                if change_pct is not None and abs(change_pct) >= 0.10:
                    signals.append(RiskSignal(
                        level="RED", code="HK_EXTREME_MOVE", market="HK",
                        message=f"{t} {n} 港股单日波动 {change_pct:.1%}（无涨跌停）",
                        action="立即评估是否触发退出预案",
                    ))

    if event_trigger_report:
        for line in event_trigger_report.splitlines():
            line = line.strip()
            if line.startswith("- 触发 risk-check："):
                num = line.split("：", 1)[-1].strip()
                try:
                    n = int(num)
                except Exception:
                    n = 0
                if n >= 8:
                    signals.append(RiskSignal(
                        level="YELLOW", code="EVENT_CLUSTER", market="ALL",
                        message=f"当日事件触发 risk-check 数量较高（{n}）",
                        action="优先复核受影响标的与赛道暴露",
                    ))
                elif n > 0:
                    signals.append(RiskSignal(
                        level="GREEN", code="EVENT_MONITOR", market="ALL",
                        message=f"当日有事件触发 risk-check（{n}）",
                        action="按清单逐项复核",
                    ))

    if not signals:
        signals.append(RiskSignal(
            level="GREEN", code="NO_CRITICAL", market="ALL",
            message="当前无新增高优先级风险",
            action="维持纪律执行与轻量监控",
        ))

    return signals


def to_markdown(signals: list[RiskSignal], date: str) -> str:
    red = [s for s in signals if s.level == "RED"]
    yellow = [s for s in signals if s.level == "YELLOW"]
    green = [s for s in signals if s.level == "GREEN"]

    lines = [
        f"# 风险分层报告（{date}）",
        "",
        f"> 生成时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"> 覆盖市场：A 股 + 港股",
        "",
        "## 风险总览",
        f"- RED: {len(red)}",
        f"- YELLOW: {len(yellow)}",
        f"- GREEN: {len(green)}",
        "",
    ]

    lines.append("## 红色风险")
    if red:
        for s in red:
            lines.append(f"- [{s.code}][{s.market}] {s.message} -> {s.action}")
    else:
        lines.append("- 无")
    lines.append("")

    lines.append("## 黄色风险")
    if yellow:
        for s in yellow:
            lines.append(f"- [{s.code}][{s.market}] {s.message} -> {s.action}")
    else:
        lines.append("- 无")
    lines.append("")

    lines.append("## 绿色项目")
    if green:
        for s in green:
            lines.append(f"- [{s.code}][{s.market}] {s.message} -> {s.action}")
    else:
        lines.append("- 无")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", required=False, default=datetime.now().strftime("%Y-%m-%d"))
    args = parser.parse_args()
    date = args.date

    portfolio = _load_yaml(ROOT / "config" / "portfolio.yaml")
    rules = _load_yaml(ROOT / "config" / "rules.yaml")
    intraday = _latest_intraday(date)

    event_report_path = ROOT / "reports" / "daily" / f"event-trigger-{date}.md"
    event_text = event_report_path.read_text(encoding="utf-8") if event_report_path.exists() else None

    signals = evaluate_portfolio(portfolio, rules, intraday, event_text)
    md = to_markdown(signals, date)

    report_dir = ROOT / "reports" / "daily"
    report_dir.mkdir(parents=True, exist_ok=True)
    out = report_dir / f"risk-report-{date}.md"
    out.write_text(md, encoding="utf-8")
    print(f"written: {out}")


if __name__ == "__main__":
    main()
