#!/usr/bin/env python3
"""Unit tests for fetch_series aggregation (no network)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_series import aggregate_yearly, yahoo_symbol_for

passed = failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print("PASS", name)
    else:
        failed += 1
        print("FAIL", name)


monthly = [["2024-01-31", 10.0], ["2024-06-30", 12.0], ["2024-12-31", 15.0],
           ["2025-03-31", 14.0], ["2025-12-31", 20.0], ["2026-01-31", 21.0]]
check("yearly last close per year",
      aggregate_yearly(monthly) == [["2024-12-31", 15.0], ["2025-12-31", 20.0], ["2026-01-31", 21.0]])
check("yearly empty", aggregate_yearly([]) == [])
check("yearly single", aggregate_yearly([["2026-11-19", 83.0]]) == [["2026-11-19", 83.0]])
check("yearly unsorted input",
      aggregate_yearly([["2025-12-31", 20.0], ["2025-01-31", 11.0]]) == [["2025-12-31", 20.0]])
check("tw suffix by market", yahoo_symbol_for({"symbol":"2330","market":"台股"}) == "2330.TW"
      and yahoo_symbol_for({"symbol":"00406A","market":"台股"}) == "00406A.TW")
check("tw suffix by digit", yahoo_symbol_for({"symbol":"2317"}) == "2317.TW")
check("us as-is", yahoo_symbol_for({"symbol":"MU","market":"美股"}) == "MU"
      and yahoo_symbol_for({"symbol":"MSFT","market":"美股"}) == "MSFT")
check("explicit suffix kept", yahoo_symbol_for({"symbol":"2330.TW"}) == "2330.TW")
check("empty symbol", yahoo_symbol_for({"symbol":""}) is None)

print(f"RESULT passed={passed} failed={failed}")
sys.exit(1 if failed else 0)
