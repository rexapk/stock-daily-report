# 自選股每日報告資料

此 repo（stock-daily-report）存放「自選股報告」App 讀取的每日分析資料，App 本身不在這裡。

## 更新方式

- 每天早上約 09:01（Asia/Taipei），Muse 產生當日報告後，先跑 `python3 tools/fetch_series.py` 抓 Yahoo Finance 週線（近2年）／月線（近10年）／年線（歷年年收盤）併入 `data/latest.json`，再更新 `valuation-seed.json` 後跑 `python3 tools/merge_valuation.py` 併入估值指標，最後推送（覆蓋），同時存一份當日封存 `data/YYYY-MM-DD.json`。某檔抓取失敗時保留該檔舊走勢、不清空。
- App 開啟時自動抓取 `https://raw.githubusercontent.com/rexapk/stock-daily-report/main/data/latest.json`，也可按「重新整理」手動抓取；抓取成功會快取在手機，下次開啟先顯示快取再更新。
- 抓取失敗（無網路、repo 尚未建立等）時，App 繼續顯示快取或內建種子資料，並在狀態列顯示失敗原因。

## 資料格式（JSON）

```json
{
  "date": "2027-01-01",
  "updated_at": "2027-01-01 09:01 Asia/Taipei",
  "headline": "當日重點一句話",
  "stocks": [
    {
      "symbol": "MU",
      "name": "美光",
      "market": "美股",
      "currency": "USD",
      "price": "680.03",
      "change_pct": -2.61,
      "price_date": "2026-12-31",
      "sections": [
        {"title": "新聞與產業", "body": "..."},
        {"title": "分析師報告", "body": "..."},
        {"title": "總結與觀察", "body": "..."}
      ],
      "sources": "Finnhub、TrendForce...",
      "series": {
        "weekly": [["2025-01-03", 123.45]],
        "monthly": [["2025-01-31", 130.0]],
        "yearly": [["2025-12-31", 150.0]]
      },
      "valuation": {
        "current": {"pe": 6.3, "forward_pe": 3.62, "peg": 0.06, "ev_ebitda": 4.31,
                    "fcf_yield_pct": 13.55, "roic_pct": 142.2,
                    "period": "TTM 至 2026-12", "source": "stockanalysis.com"},
        "history": {"pe": [["FY2025", 15.94], ["FY2026", 12.71]],
                    "ev_ebitda": [], "roic_pct": [], "fcf_yield_pct": []},
        "notes": "定義與口徑說明"
      }
    }
  ]
}
```

- `market`：`美股` 或 `台股`，App 依此分組顯示。
- `price`：字串，保留原始小數位數；`change_pct`：數字（百分比，如 -2.61 表示 -2.61%）。
- `price_date`：價格所屬交易日（美股為前一交易日收盤，台股為最近交易日收盤）。
- 個股段落：一般股票用「新聞與產業／分析師報告／總結與觀察」；ETF 用「配息/折溢價/淨值／總結與觀察」。
- `series`：週/月/年收盤走勢 `[[日期, 收盤價], ...]`，由 `tools/fetch_series.py` 從 Yahoo Finance 抓取（台股代號加 `.TW`）；頂層另有 `series_source`、`series_updated`。新上市標的歷史短屬正常。
- `valuation`：估值指標，由 `tools/merge_valuation.py` 從 `valuation-seed.json` 併入（頂層另有 `valuation_as_of`）；ETF 為 `null`。歷史為財年值，`null` 表示無意義/缺資料（如虧損年 PE），App 顯示缺口不補零。缺資料一律 null，不編造。
- 缺欄位時 App 顯示「無資料」，不會閃退；但推送前仍應確認 JSON 合法且 11 檔齊全。
- App 自訂個股（使用者自行新增）不經此 repo，App 直接抓 Yahoo Finance 股價與線圖；要納入每日分析需把代號加入下方名單。

## 名單（11 項）

美股：MU、NVDA、TSLA、GOOGL、SPCX、ANT
台股：2330、0050、00878、00919、00406A

內容為彙整公開資料與轉述分析師看法，不構成買賣建議；分析師目標價均註明機構與來源。
