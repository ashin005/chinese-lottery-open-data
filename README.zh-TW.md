# Open Chinese Lottery Historical Datasets（公開歷史開獎開放數據集：新澳六合彩 / 大樂透 / 雙色球）

[![Daily Data Sync](https://img.shields.io/badge/sync-daily%20automated-0f766e.svg)](https://1386668.com/zh-hant/open-data/)
[![GitHub Pages Portal](https://img.shields.io/badge/portal-GitHub%20Pages-0ea5e9.svg)](https://ashin005.github.io/chinese-lottery-open-data/)
[![Format: UTF-8 CSV](https://img.shields.io/badge/format-UTF--8%20CSV-blue.svg)](https://1386668.com/zh-hant/data-download/)
[![License: CC BY 4.0](https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

專為機率統計教學、時間序列分析、隨機性檢驗與資料視覺化整理的公開歷史開獎 UTF-8 CSV 開放數據集（CC BY 4.0 授權）。

> **GitHub Pages 繁簡雙語門戶**：[https://ashin005.github.io/chinese-lottery-open-data/](https://ashin005.github.io/chinese-lottery-open-data/)  
> **繁體中文 31 頁數據專區**：[新澳AI智算開放數據中心 (1386668.com/zh-hant/open-data/)](https://1386668.com/zh-hant/open-data/) ｜ [簡體版 README](README.md)

---

## 數據集即時快照（Live Snapshot）

<!-- LIVE_STATS_START -->
- **數據最後同步**：`2026-12-29 21:10 UTC`
- **新澳門六合彩**（`data/xinao-history.csv`）：共 **2414** 期（2020-05-18 至 2026-12-29），最新第 [`2026363`](https://1386668.com/history/2026363/) 期：`37 40 46 25 01 09` + 特碼 **`07`（鼠 · 紅波）**
- **超級大樂透**（`data/dlt-history.csv`）：共 **2967** 期，最新 第 `26149` 期（2026-12-28）
- **福彩雙色球**（`data/ssq-history.csv`）：共 **3547** 期，最新 第 `2026150` 期（2026-12-29）
- **當前特碼遺漏 Top 8**：`29`(172期)、`37`(147期)、`39`(129期)、`09`(100期)、`35`(92期)、`33`(89期)、`10`(82期)、`32`(79期)（完整統計：[繁體遺漏總表](https://1386668.com/zh-hant/tools/omission/)）
<!-- LIVE_STATS_END -->

---

## 檔案結構與線上工具對應（繁體 31 頁專區）

| 檔案路徑 | 說明 | 主要欄位 | 線上工具 |
| --- | --- | --- | --- |
| `data/xinao-history.csv` | 新澳門六合彩全量公開歷史（2020–2026，每日同步） | `期号,开奖日期,平码1..平码6,特码,平码生肖,特码生肖` | [繁體開獎總覽](https://1386668.com/zh-hant/) · [開獎實況回放](https://1386668.com/zh-hant/live/) · [即時檢索](https://1386668.com/zh-hant/history/search/) · [CSV下載](https://1386668.com/zh-hant/data-download/) |
| `data/zodiac-wave-2026.csv` | 2026 丙午馬年 01–49 碼波色、生肖、單雙大小與頻次表 | `number,wave_cn,wave_en,zodiac_2026,parity,size,tail,special_freq_2026,total_freq_2026` | [2026馬年生肖表](https://1386668.com/zh-hant/zodiac-table/) · [2026波色表](https://1386668.com/zh-hant/tools/wave-table/) · [49碼遺漏榜](https://1386668.com/zh-hant/tools/omission/) · [膽拖計算器](https://1386668.com/zh-hant/tools/dantuo-calc/) |
| `data/dlt-history.csv` | 超級大樂透全量公開歷史 | `期号,开奖日期,前区1..5,后区1..2,销售额,奖池` | [大樂透統計](https://1386668.com/dlt/statistics/) |
| `data/ssq-history.csv` | 福彩雙色球全量公開歷史 | `期号,开奖日期,红球1..6,蓝球,销售额,奖池` | [雙色球統計](https://1386668.com/ssq/statistics/) |
| `docs/index.html` | GitHub Pages 靜態開放數據門戶（每日自動更新） | 最新快照、生肖波色對照、近 15 期與遺漏 Top 10 | [開啟線上門戶](https://ashin005.github.io/chinese-lottery-open-data/) |
| `scripts/analyze_stats.py` | 零第三方依賴 Python 統計驗證腳本 | 標準函式庫 `csv` / `collections` | [平特一肖統計](https://1386668.com/zh-hant/pingte/) · [免費繁體掛件](https://1386668.com/zh-hant/widgets/) |

---

## 快速驗證（Python）

```bash
python scripts/analyze_stats.py
```

---

## 免責聲明與授權規範

每期攪珠開獎皆屬獨立隨機事件，本倉庫所載歷史紀錄、遺漏期數、冷熱統計與圖表僅供資料分析、機率教學與歷史歸檔核對參考，絕不預測亦不保證任何未來結果。授權採 [CC BY 4.0](LICENSE)。
