#!/usr/bin/env python3
"""Merge valuation-seed.json into data/latest.json as stocks[].valuation.

Stdlib only. Run daily by cron after updating valuation-seed.json
(and after fetch_series.py), before pushing latest.json to GitHub.

Symbols present in valuation-seed.json get their valuation object
{current, history, notes}; symbols not present (ETFs) get valuation: null.
All other fields (sections, series, ...) are preserved untouched.
"""
import json
import os
import sys

ETF_SYMBOLS = {"QQQ", "0050", "00878", "00919", "00406A"}


def merge(report, valuation_seed):
    """Return (merged_report, summary_lines). Pure function for testing."""
    seed_stocks = (valuation_seed or {}).get("stocks") or {}
    lines = []
    for stock in report.get("stocks", []):
        symbol = stock.get("symbol", "")
        entry = seed_stocks.get(symbol)
        if entry:
            stock["valuation"] = {
                "current": entry.get("current") or {},
                "history": entry.get("history") or {},
                "notes": entry.get("notes") or "",
            }
            hist = stock["valuation"]["history"]
            counts = {k: len(v or []) for k, v in hist.items()}
            lines.append(f"{symbol}: valuation merged history={counts}")
        else:
            stock["valuation"] = None
            kind = "ETF" if symbol in ETF_SYMBOLS else "no seed data"
            lines.append(f"{symbol}: valuation=null ({kind})")
    if valuation_seed.get("as_of"):
        report["valuation_as_of"] = valuation_seed["as_of"]
    return report, lines


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    latest_path = os.path.normpath(os.path.join(here, "..", "data", "latest.json"))
    seed_path = os.path.normpath(os.path.join(here, "..", "valuation-seed.json"))
    if len(sys.argv) > 1:
        latest_path = sys.argv[1]
    if len(sys.argv) > 2:
        seed_path = sys.argv[2]
    with open(latest_path, encoding="utf-8") as f:
        report = json.load(f)
    with open(seed_path, encoding="utf-8") as f:
        valuation_seed = json.load(f)

    report, lines = merge(report, valuation_seed)
    with open(latest_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
        f.write("\n")
    for line in lines:
        print(line)
    with_data = sum(1 for s in report.get("stocks", []) if s.get("valuation"))
    print(f"wrote {latest_path} valuation_as_of={report.get('valuation_as_of')} "
          f"stocks_with_valuation={with_data}/{len(report.get('stocks', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
