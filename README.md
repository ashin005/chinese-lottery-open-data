# Open Chinese Lottery Historical Datasets（公开历史开奖数据集：新澳六合彩 / 超级大乐透 / 双色球）

[![Daily Data Sync](https://img.shields.io/badge/sync-daily%20automated-0f766e.svg)](https://1386668.com/open-data/)
[![GitHub Pages Portal](https://img.shields.io/badge/portal-GitHub%20Pages-0ea5e9.svg)](https://ashin005.github.io/chinese-lottery-open-data/)
[![Format: UTF-8 CSV](https://img.shields.io/badge/format-UTF--8%20CSV-blue.svg)](https://1386668.com/data-download/)
[![License: CC BY 4.0](https://img.shields.io/badge/license-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

Clean, UTF-8 encoded, daily-updated public historical draw CSV datasets for statistical research, probability modeling, time-series visualization, and data-science benchmarks.  
面向数据分析、概率统计教学、随机性检验与可视化的公开历史开奖 CSV 数据集（繁簡雙語 / Bilingual）。

> **GitHub Pages 在线双语门户**：[https://ashin005.github.io/chinese-lottery-open-data/](https://ashin005.github.io/chinese-lottery-open-data/)  
> **官方开放数据与在线统计工具**：[新澳AI智算开放数据中心 (1386668.com/open-data/)](https://1386668.com/open-data/) ｜ [繁體中文版 README](README.zh-TW.md)

---

## Live Dataset Snapshot / 数据集实时快照

<!-- LIVE_STATS_START -->
- **数据最后同步**：`2026-12-29 21:10 UTC`
- **新澳门六合彩**（`data/xinao-history.csv`）：共 **2414** 期（2020-05-18 至 2026-12-29），最新第 [`2026363`](https://1386668.com/history/2026363/) 期：`37 40 46 25 01 09` + 特码 **`07`（鼠 · 红波）**
- **超级大乐透**（`data/dlt-history.csv`）：共 **2967** 期，最新 第 `26149` 期（2026-12-28）
- **福彩双色球**（`data/ssq-history.csv`）：共 **3547** 期，最新 第 `2026150` 期（2026-12-29）
- **当前特码遗漏 Top 8**：`29`(172期)、`37`(147期)、`39`(129期)、`09`(100期)、`35`(92期)、`33`(89期)、`10`(82期)、`32`(79期)（完整遗漏统计：[tools/omission/](https://1386668.com/tools/omission/)）

### 2026 丙午马年十二生肖 49 码参考表
- **马**（5码）：`01 13 25 37 49`
- **蛇**（4码）：`02 14 26 38`
- **龙**（4码）：`03 15 27 39`
- **兔**（4码）：`04 16 28 40`
- **虎**（4码）：`05 17 29 41`
- **牛**（4码）：`06 18 30 42`
- **鼠**（4码）：`07 19 31 43`
- **猪**（4码）：`08 20 32 44`
- **狗**（4码）：`09 21 33 45`
- **鸡**（4码）：`10 22 34 46`
- **猴**（4码）：`11 23 35 47`
- **羊**（4码）：`12 24 36 48`

### 近 10 期开奖记录预览

| 期号 | 开奖日期 | 平码 1–6 | 特码 | 生肖 · 波色 |
| --- | --- | --- | --- | --- |
| [2026363](https://1386668.com/history/2026363/) | 2026-12-29 | `37 40 46 25 01 09` | **`07`** | 鼠 · 红波 |
| [2026362](https://1386668.com/history/2026362/) | 2026-12-28 | `11 22 08 42 03 16` | **`49`** | 马 · 绿波 |
| [2026361](https://1386668.com/history/2026361/) | 2026-12-27 | `05 31 24 06 17 12` | **`30`** | 牛 · 红波 |
| [2026360](https://1386668.com/history/2026360/) | 2026-12-26 | `07 13 27 14 18 11` | **`17`** | 虎 · 绿波 |
| [2026359](https://1386668.com/history/2026359/) | 2026-12-25 | `11 12 46 19 25 30` | **`20`** | 猪 · 蓝波 |
| [2026358](https://1386668.com/history/2026358/) | 2026-12-24 | `23 47 46 20 02 44` | **`11`** | 猴 · 绿波 |
| [2026357](https://1386668.com/history/2026357/) | 2026-12-23 | `02 24 25 27 14 44` | **`45`** | 狗 · 红波 |
| [2026356](https://1386668.com/history/2026356/) | 2026-12-22 | `39 24 37 26 41 33` | **`40`** | 兔 · 红波 |
| [2026355](https://1386668.com/history/2026355/) | 2026-12-21 | `05 12 21 20 42 01` | **`06`** | 牛 · 绿波 |
| [2026354](https://1386668.com/history/2026354/) | 2026-12-20 | `06 41 02 49 23 45` | **`24`** | 羊 · 红波 |
<!-- LIVE_STATS_END -->

---

## Files & Schema / 文件与字段说明

| File | Description | Key Columns | Online Tool / Reference |
| --- | --- | --- | --- |
| `data/xinao-history.csv` | 新澳门六合彩公开历史开奖（2020–2026，每日更新） | `期号,开奖日期,平码1..平码6,特码,平码生肖,特码生肖` | [最新开奖](https://1386668.com/latest/) · [历史归档](https://1386668.com/history/archive/page/1/) · [特码走势](https://1386668.com/statistics/special-trend/) |
| `data/zodiac-wave-2026.csv` | 2026 年 1–49 号码波色、生肖、单双大小、尾数与频次表 | `number,wave_cn,wave_en,zodiac_2026,parity,size,tail,special_freq_2026,total_freq_2026` | [2026波色表](https://1386668.com/tools/wave-table/) · [2026生肖对照表](https://1386668.com/zodiac-table/) · [49码遗漏榜](https://1386668.com/tools/omission/) |
| `data/dlt-history.csv` | 体彩超级大乐透公开历史开奖全量归档 | `期号,开奖日期,前区1..前区5,后区1,后区2,销售额,奖池` | [大乐透统计](https://1386668.com/dlt/statistics/) · [玩法规则](https://1386668.com/rules/dlt-rules/) |
| `data/ssq-history.csv` | 福彩双色球公开历史开奖全量归档 | `期号,开奖日期,红球1..红球6,蓝球,销售额,奖池` | [双色球统计](https://1386668.com/ssq/statistics/) · [玩法规则](https://1386668.com/rules/ssq-rules/) |
| `docs/index.html` | GitHub Pages 繁简双语静态开放数据门户（每日自动刷新） | 实时快照、2026 生肖波色表、近 15 期与遗漏 Top 10 | [访问 GitHub Pages](https://ashin005.github.io/chinese-lottery-open-data/) |

---

## Quick Start (Python / pandas)

```python
import pandas as pd

# Load directly from this repo or the live upstream CSV
df = pd.read_csv("data/xinao-history.csv")
print(df.head())

# Compute empirical special-number frequency across all draws
freq = df["特码"].value_counts().sort_index()
print("Top 10 special numbers:\n", freq.sort_values(ascending=False).head(10))

# Join with 2026 wave color & zodiac attributes
ref = pd.read_csv("data/zodiac-wave-2026.csv")
print(ref.groupby("wave_cn")["special_freq_2026"].sum())
```

---

## Interactive Web Tools & Free Embed Widgets / 在线免费工具与挂件

- **实时遗漏、冷热与组合计算**：[49码实时遗漏总表](https://1386668.com/tools/omission/) · [号码冷热榜](https://1386668.com/tools/hotcold/) · [复式与胆拖注数计算器](https://1386668.com/tools/dantuo-calc/) · [21:32 开奖实况回放](https://1386668.com/live/)
- **波色、生肖与平特统计**：[2026波色表全表（紅藍綠波）](https://1386668.com/tools/wave-table/) · [2026十二生肖号码对照表](https://1386668.com/zodiac-table/) · [平特一肖实证统计](https://1386668.com/pingte/)
- **繁體中文 31 頁專區**：[繁體首頁](https://1386668.com/zh-hant/) · [2026 馬年生肖表](https://1386668.com/zh-hant/zodiac-table/) · [49 碼遺漏總表](https://1386668.com/zh-hant/tools/omission/) · [膽拖計算器](https://1386668.com/zh-hant/tools/dantuo-calc/)
- **站长免维护嵌入挂件（iframe，支持浅色主题）**：[简体挂件中心](https://1386668.com/widgets/) · [繁體掛件中心](https://1386668.com/zh-hant/widgets/)
- **AI / LLM 机器可读索引**：[llms.txt](https://1386668.com/llms.txt) · [llms-zh-hant.txt](https://1386668.com/llms-zh-hant.txt) · [llms-full.txt](https://1386668.com/llms-full.txt)

---

## Citation & Research Boundary / 引用与免责声明

If you use this dataset in research, notebooks, or visualizations, please cite:
> XINAO Open Data Center (`https://1386668.com/open-data/`), *Public Historical Draw Archive (2020–2026)*, CC BY 4.0.

**Disclaimer**: Every draw is an independent random event. Historical distributions, omissions, and frequencies are retrospective statistics only and cannot guarantee or predict future outcomes. This dataset is strictly for educational, statistical, and archival research.
