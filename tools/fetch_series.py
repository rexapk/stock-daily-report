#!/usr/bin/env python3
"""Fetch weekly/monthly/yearly close series from Yahoo Finance chart API
and merge into data/latest.json as stocks[].series {weekly,monthly,yearly}.

Stdlib only. Run daily before pushing latest.json to GitHub.
Per-symbol failure keeps existing series and reports; never wipes data.
"""
import json
import os
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone, timedelta

def yahoo_symbol_for(stock):
    """Derive Yahoo symbol from a latest.json stock entry.

    Taiwan market (or digit-leading symbol) -> symbol + ".TW";
    US symbols as-is. Future additions to latest.json are auto-included.
    """
    symbol = (stock.get("symbol") or "").strip().upper()
    if not symbol:
        return None
    if "." in symbol:
        return symbol
    if stock.get("market") == "台股" or symbol[0].isdigit():
        return symbol + ".TW"
    return symbol
BASE = "https://query1.finance.yahoo.com/v8/finance/chart/{sym}?range={rng}&interval={interval}"
HEADERS = {"User-Agent": "Mozilla/5.0"}


def fetch_closes(yahoo_symbol, rng, interval):
    """Return [[YYYY-MM-DD, close], ...] sorted, nulls skipped, 2dp."""
    url = BASE.format(sym=urllib.request.quote(yahoo_symbol), rng=rng, interval=interval)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    result = data["chart"]["result"][0]
    timestamps = result.get("timestamp") or []
    closes = result["indicators"]["quote"][0].get("close") or []
    series = []
    for ts, close in zip(timestamps, closes):
        if close is None:
            continue
        date = datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d")
        series.append([date, round(float(close), 2)])
    series.sort(key=lambda p: p[0])
    return series


def aggregate_yearly(monthly_series):
    """Last close of each calendar year from monthly [[date, close], ...]."""
    by_year = {}
    for date, close in monthly_series:
        year = date[:4]
        if year not in by_year or date > by_year[year][0]:
            by_year[year] = [date, close]
    return [by_year[y] for y in sorted(by_year)]


def fetch_symbol_series(yahoo_symbol):
    weekly = fetch_closes(yahoo_symbol, "2y", "1wk")
    monthly = fetch_closes(yahoo_symbol, "10y", "1mo")
    max_monthly = fetch_closes(yahoo_symbol, "max", "1mo")
    yearly = aggregate_yearly(max_monthly)
    return {"weekly": weekly, "monthly": monthly, "yearly": yearly}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    latest_path = os.path.normpath(os.path.join(here, "..", "data", "latest.json"))
    if len(sys.argv) > 1:
        latest_path = sys.argv[1]
    with open(latest_path, encoding="utf-8") as f:
        report = json.load(f)

    taipei = timezone(timedelta(hours=8))
    today = datetime.now(taipei).strftime("%Y-%m-%d")
    failures = []
    for stock in report.get("stocks", []):
        symbol = stock.get("symbol", "")
        yahoo_symbol = yahoo_symbol_for(stock)
        if not yahoo_symbol:
            failures.append(f"{symbol}: empty symbol, kept existing")
            print(f"{symbol}: SKIP empty symbol")
            continue
        try:
            series = fetch_symbol_series(yahoo_symbol)
            if not series["weekly"] and not series["monthly"] and not series["yearly"]:
                raise ValueError("empty series returned")
            stock["series"] = series
            print(f"{symbol} ({yahoo_symbol}): weekly={len(series['weekly'])} "
                  f"monthly={len(series['monthly'])} yearly={len(series['yearly'])}")
        except Exception as e:
            failures.append(f"{symbol}: {type(e).__name__}: {e}")
            kept = stock.get("series", {})
            print(f"{symbol} ({yahoo_symbol}): FAIL {type(e).__name__}: {e} "
                  f"(kept existing weekly={len(kept.get('weekly', []))} "
                  f"monthly={len(kept.get('monthly', []))} yearly={len(kept.get('yearly', []))})")

    report["series_source"] = "Yahoo Finance"
    if len(failures) < len(report.get("stocks", [])):
        report["series_updated"] = today
    with open(latest_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"wrote {latest_path} series_updated={report.get('series_updated')}")
    if failures:
        print("FAILURES (existing series kept):")
        for line in failures:
            print(" -", line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
