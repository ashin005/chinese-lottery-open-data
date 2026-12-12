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
- **数据最后同步**：`2026-12-12 07:03 UTC`
- **新澳门六合彩**（`data/xinao-history.csv`）：共 **2396** 期（2020-05-18 至 2026-12-11），最新第 [`2026345`](https://1386668.com/history/2026345/) 期：`01 37 23 39 21 30` + 特码 **`46`（鸡 · 红波）**
- **超级大乐透**（`data/dlt-history.csv`）：共 **2959** 期，最新 第 `26141` 期（2026-12-09）
- **福彩双色球**（`data/ssq-history.csv`）：共 **3539** 期，最新 第 `2026142` 期（2026-12-10）
- **当前特码遗漏 Top 8**：`29`(154期)、`37`(129期)、`39`(111期)、`16`(92期)、`30`(83期)、`09`(82期)、`49`(80期)、`35`(74期)（完整遗漏统计：[tools/omission/](https://1386668.com/tools/omission/)）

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
| [2026345](https://1386668.com/history/2026345/) | 2026-12-11 | `01 37 23 39 21 30` | **`46`** | 鸡 · 红波 |
| [2026344](https://1386668.com/history/2026344/) | 2026-12-10 | `34 36 38 20 23 40` | **`13`** | 马 · 红波 |
| [2026343](https://1386668.com/history/2026343/) | 2026-12-09 | `31 10 19 09 45 39` | **`01`** | 马 · 红波 |
| [2026342](https://1386668.com/history/2026342/) | 2026-12-08 | `14 09 28 05 10 06` | **`12`** | 羊 · 红波 |
| [2026341](https://1386668.com/history/2026341/) | 2026-12-07 | `28 01 43 31 42 10` | **`04`** | 兔 · 蓝波 |
| [2026340](https://1386668.com/history/2026340/) | 2026-12-06 | `24 45 01 26 03 30` | **`27`** | 龙 · 绿波 |
| [2026339](https://1386668.com/history/2026339/) | 2026-12-05 | `16 03 30 38 24 25` | **`14`** | 蛇 · 蓝波 |
| [2026338](https://1386668.com/history/2026338/) | 2026-12-04 | `02 22 19 09 46 40` | **`42`** | 牛 · 蓝波 |
| [2026337](https://1386668.com/history/2026337/) | 2026-12-03 | `48 03 26 33 25 11` | **`02`** | 蛇 · 红波 |
| [2026336](https://1386668.com/history/2026336/) | 2026-12-02 | `33 25 17 42 07 46` | **`02`** | 蛇 · 红波 |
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
