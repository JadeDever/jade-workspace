#!/usr/bin/env python3
"""统一数据源适配层：A 股 + 港股行情与事件获取。

数据源:
- 腾讯行情 qt.gtimg.cn: A 股 + 港股日频/盘中（主源）
- 新浪行情 hq.sinajs.cn: A 股盘中（副源，交叉验证）
- AKShare: A 股 + 港股个股新闻 / 宏观要闻

所有函数返回标准化 dict，调用方无需关心底层数据源差异。
"""
from __future__ import annotations

import re
import time
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import requests

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parents[1]
CONFIG_DIR = ROOT / "config"

# ────────────────────────────────────────────────
# 工具函数
# ────────────────────────────────────────────────

def _to_float(v: str | Any) -> float | None:
    try:
        return float(v)
    except Exception:
        return None


def _load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    try:
        import yaml
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except Exception:
        text = path.read_text(encoding="utf-8")
        tickers = re.findall(r'ticker:\s*"([0-9A-Za-z]+)"', text)
        names = re.findall(r'name:\s*"([^"]+)"', text)
        markets = re.findall(r'market:\s*"([^"]+)"', text)
        items = []
        for i, t in enumerate(tickers):
            items.append({
                "ticker": t,
                "name": names[i] if i < len(names) else t,
                "market": markets[i] if i < len(markets) else "CN-A",
                "asset_type": "stock",
            })
        return {"_fallback_items": items}


def ticker_prefix(ticker: str, market: str) -> str:
    """生成数据源需要的带前缀 ticker。"""
    if market == "HK":
        return "hk" + ticker.zfill(5)
    if ticker.startswith(("5", "6", "9")):
        return "sh" + ticker
    return "sz" + ticker


# ────────────────────────────────────────────────
# 标的收集
# ────────────────────────────────────────────────

@dataclass
class Target:
    ticker: str
    name: str
    market: str = "CN-A"
    asset_type: str = "stock"

    @property
    def prefixed(self) -> str:
        return ticker_prefix(self.ticker, self.market)


def collect_targets() -> list[Target]:
    """从 portfolio + watchlist 收集所有需要关注的标的。"""
    portfolio = _load_yaml(CONFIG_DIR / "portfolio.yaml")
    watchlist = _load_yaml(CONFIG_DIR / "watchlist.yaml")

    seen: dict[str, Target] = {}

    for p in portfolio.get("positions", portfolio.get("_fallback_items", [])) or []:
        t = str(p.get("ticker", "")).strip()
        if t:
            key = f"{p.get('market', 'CN-A')}:{t}"
            seen[key] = Target(
                ticker=t,
                name=p.get("name", t),
                market=p.get("market", "CN-A"),
                asset_type=p.get("asset_type", "stock"),
            )

    for section in ("stocks", "hk_stocks", "etfs"):
        for w in watchlist.get(section, watchlist.get("_fallback_items", [])) or []:
            t = str(w.get("ticker", "")).strip()
            if t:
                mkt = w.get("market", "HK" if section == "hk_stocks" else "CN-A")
                key = f"{mkt}:{t}"
                seen.setdefault(key, Target(
                    ticker=t,
                    name=w.get("name", t),
                    market=mkt,
                    asset_type=w.get("asset_type", "etf" if section == "etfs" else "stock"),
                ))

    return list(seen.values())


# ────────────────────────────────────────────────
# 腾讯行情
# ────────────────────────────────────────────────

def fetch_tencent(codes: list[str]) -> tuple[dict[str, dict[str, Any]], str | None]:
    """批量拉取腾讯行情。codes 格式：sz300124 / sh600519 / hk00700。"""
    if not codes:
        return {}, None
    try:
        q = ",".join(codes)
        url = f"https://qt.gtimg.cn/q={q}"
        r = requests.get(url, timeout=10)
        r.raise_for_status()
        out: dict[str, dict[str, Any]] = {}
        for line in r.text.split(";"):
            line = line.strip()
            if not line.startswith("v_"):
                continue
            m = re.match(r'v_(sh|sz|hk)(\d+)="(.*)"', line)
            if not m:
                continue
            prefix = m.group(1)
            ticker = m.group(2)
            fs = m.group(3).split("~")

            if prefix == "hk":
                if len(fs) < 35:
                    continue
                out[f"HK:{ticker}"] = {
                    "name": fs[1],
                    "last_price": _to_float(fs[35]) or _to_float(fs[19]),
                    "prev_close": _to_float(fs[3]),
                    "high": _to_float(fs[33]),
                    "low": _to_float(fs[34]),
                    "volume": _to_float(fs[29]) or _to_float(fs[6]),
                    "turnover": _to_float(fs[37]) if len(fs) > 37 else None,
                }
            else:
                if len(fs) < 40:
                    continue
                out[f"CN-A:{ticker}"] = {
                    "name": fs[1],
                    "last_price": _to_float(fs[3]),
                    "prev_close": _to_float(fs[4]),
                    "high": _to_float(fs[33]),
                    "low": _to_float(fs[34]),
                    "volume": _to_float(fs[36]),
                    "turnover": _to_float(fs[37]),
                }
        return out, None
    except Exception as e:
        return {}, str(e)


# ────────────────────────────────────────────────
# 新浪行情（A 股专用副源）
# ────────────────────────────────────────────────

def fetch_sina(codes: list[str]) -> tuple[dict[str, dict[str, Any]], str | None]:
    """批量拉取新浪行情，仅支持 A 股（sh/sz 前缀）。"""
    a_codes = [c for c in codes if not c.startswith("hk")]
    if not a_codes:
        return {}, None
    try:
        q = ",".join(a_codes)
        url = f"https://hq.sinajs.cn/list={q}"
        headers = {"Referer": "https://finance.sina.com.cn", "User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        out: dict[str, dict[str, Any]] = {}
        for line in r.text.splitlines():
            m = re.match(r'var hq_str_(sh|sz)(\d+)="(.*)";', line.strip())
            if not m:
                continue
            ticker = m.group(2)
            fs = m.group(3).split(",")
            if len(fs) < 10:
                continue
            out[f"CN-A:{ticker}"] = {
                "name": fs[0],
                "last_price": _to_float(fs[3]),
                "prev_close": _to_float(fs[2]),
                "high": _to_float(fs[4]),
                "low": _to_float(fs[5]),
                "volume": _to_float(fs[8]),
                "turnover": _to_float(fs[9]),
            }
        return out, None
    except Exception as e:
        return {}, str(e)


# ────────────────────────────────────────────────
# 合并行情（双源交叉验证）
# ────────────────────────────────────────────────

@dataclass
class QuoteResult:
    ticker: str
    name: str
    market: str
    asset_type: str
    last_price: float | None = None
    prev_close: float | None = None
    high: float | None = None
    low: float | None = None
    volume: float | None = None
    turnover: float | None = None
    confidence: str = "medium"
    cross_validated: bool = False
    source_notes: str = ""


def fetch_merged_quotes(targets: list[Target]) -> tuple[list[QuoteResult], dict[str, Any]]:
    """拉取所有标的行情，A 股双源交叉验证，港股单源。"""
    codes = [t.prefixed for t in targets]
    ten_map, ten_err = fetch_tencent(codes)
    sin_map, sin_err = fetch_sina(codes)

    provider_meta = {
        "primary": "tencent-qt",
        "secondary": "sina-hq",
        "primary_ok": bool(ten_map),
        "secondary_ok": bool(sin_map),
        "primary_error": ten_err,
        "secondary_error": sin_err,
    }

    results: list[QuoteResult] = []
    for t in targets:
        key = f"{t.market}:{t.ticker}"
        a = ten_map.get(key)
        b = sin_map.get(key)

        if not a and not b:
            continue

        chosen = a or b
        qr = QuoteResult(
            ticker=t.ticker,
            name=t.name,
            market=t.market,
            asset_type=t.asset_type,
            last_price=chosen.get("last_price"),
            prev_close=chosen.get("prev_close"),
            high=chosen.get("high"),
            low=chosen.get("low"),
            volume=chosen.get("volume"),
            turnover=chosen.get("turnover"),
        )

        if a and b and a.get("last_price") and b.get("last_price"):
            pa, pb = float(a["last_price"]), float(b["last_price"])
            if pa > 0:
                diff = abs(pa - pb) / pa
                qr.cross_validated = True
                if diff <= 0.003:
                    qr.confidence = "high"
                    qr.source_notes = f"dual-source-consistent diff={diff:.4%}"
                    qr.last_price = pa
                else:
                    qr.confidence = "low"
                    qr.source_notes = f"dual-source-diverged diff={diff:.4%}"
                    qr.last_price = round((pa + pb) / 2, 3)
        elif a:
            qr.confidence = "medium"
            qr.source_notes = "tencent-only"
        else:
            qr.confidence = "medium"
            qr.source_notes = "sina-only"

        if t.market == "HK" and a:
            qr.confidence = "medium"
            qr.source_notes = "tencent-hk-single-source"

        results.append(qr)

    return results, provider_meta


# ────────────────────────────────────────────────
# 事件抓取
# ────────────────────────────────────────────────

def fetch_ticker_news_cn(ticker: str, name: str, market_date: str,
                          max_items: int = 5) -> list[dict]:
    """A 股个股新闻（东方财富）。"""
    try:
        import akshare as ak
        df = ak.stock_news_em(symbol=ticker)
        if df is None or df.empty:
            return []
        items = []
        for _, row in df.head(max_items).iterrows():
            pub_time = str(row.get("发布时间", "")).strip()
            items.append({
                "raw_id": f"{ticker}-news-{len(items)+1}",
                "event_time": pub_time or f"{market_date}T00:00:00",
                "source": "eastmoney-stock-news",
                "title": str(row.get("新闻标题", "")).strip(),
                "content": str(row.get("新闻内容", "")).strip()[:500],
                "tickers": [ticker],
                "ticker_name": name,
                "market": "CN-A",
                "publisher": str(row.get("文章来源", "")).strip(),
                "tags": ["新闻", ticker],
            })
        return items
    except Exception as e:
        print(f"  WARN fetch_news CN {ticker}: {e}")
        return []


def fetch_ticker_news_hk(ticker: str, name: str, market_date: str,
                          max_items: int = 5) -> list[dict]:
    """港股个股新闻（东方财富港股新闻接口）。"""
    try:
        import akshare as ak
        df = ak.stock_news_em(symbol=ticker)
        if df is None or df.empty:
            return []
        items = []
        for _, row in df.head(max_items).iterrows():
            pub_time = str(row.get("发布时间", "")).strip()
            items.append({
                "raw_id": f"hk{ticker}-news-{len(items)+1}",
                "event_time": pub_time or f"{market_date}T00:00:00",
                "source": "eastmoney-hk-news",
                "title": str(row.get("新闻标题", "")).strip(),
                "content": str(row.get("新闻内容", "")).strip()[:500],
                "tickers": [ticker],
                "ticker_name": name,
                "market": "HK",
                "publisher": str(row.get("文章来源", "")).strip(),
                "tags": ["港股新闻", ticker],
            })
        return items
    except Exception as e:
        print(f"  WARN fetch_news HK {ticker}: {e}")
        return []


def fetch_macro_news(market_date: str, max_items: int = 5) -> list[dict]:
    """CCTV 宏观要闻。"""
    try:
        import akshare as ak
        date_str = market_date.replace("-", "")
        df = ak.news_cctv(date=date_str)
        if df is None or df.empty:
            return []
        items = []
        for _, row in df.head(max_items).iterrows():
            items.append({
                "raw_id": f"cctv-{len(items)+1}",
                "event_time": str(row.get("date", market_date)),
                "source": "news-cctv",
                "title": str(row.get("title", "")).strip(),
                "content": str(row.get("content", "")).strip()[:500],
                "tickers": [],
                "ticker_name": None,
                "market": "ALL",
                "publisher": "CCTV财经",
                "tags": ["宏观"],
            })
        return items
    except Exception as e:
        print(f"  WARN fetch_macro: {e}")
        return []


def fetch_all_events(market_date: str, max_per_ticker: int = 5) -> list[dict]:
    """拉取所有标的的事件（A 股 + 港股 + 宏观）。"""
    targets = collect_targets()
    all_items: list[dict] = []

    for t in targets:
        print(f"  fetching news: {t.market}:{t.ticker} {t.name}")
        if t.market == "HK":
            news = fetch_ticker_news_hk(t.ticker, t.name, market_date, max_per_ticker)
        else:
            news = fetch_ticker_news_cn(t.ticker, t.name, market_date, max_per_ticker)
        all_items.extend(news)
        if news:
            print(f"    -> {len(news)} items")
        time.sleep(0.3)

    macro = fetch_macro_news(market_date)
    if macro:
        print(f"  cctv macro: {len(macro)} items")
    all_items.extend(macro)

    return all_items
