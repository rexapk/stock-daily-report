#!/usr/bin/env python3
"""Unit tests for fetch_series aggregation (no network)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_series import aggregate_yearly, SYMBOL_MAP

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
check("symbol map 11", len(SYMBOL_MAP) == 11)
check("tw suffix", SYMBOL_MAP["2330"] == "2330.TW" and SYMBOL_MAP["00406A"] == "00406A.TW")
check("us as-is", SYMBOL_MAP["MU"] == "MU" and SYMBOL_MAP["ANT"] == "ANT")

print(f"RESULT passed={passed} failed={failed}")
sys.exit(1 if failed else 0)
