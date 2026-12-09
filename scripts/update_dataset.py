#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""update_dataset.py — 拉取并清洗公开开奖 CSV（新澳六合彩 / 超级大乐透 / 福彩双色球），
生成 2026 波色生肖对照表 CSV 与 GitHub Pages 繁简双语门户 docs/index.html，
同步更新 README.md / README.zh-TW.md / huggingface / kaggle，并执行零敏感词合规自检。

数据源：https://1386668.com/open-data/
"""
from __future__ import annotations

import csv
import html
import json
import os
import re
import shutil
import sys
import urllib.request
from collections import Counter
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST_ROOT = os.path.dirname(ROOT)
DATA_DIR = os.path.join(ROOT, "data")
DOCS_DIR = os.path.join(ROOT, "docs")
README_PATH = os.path.join(ROOT, "README.md")
README_TW_PATH = os.path.join(ROOT, "README.zh-TW.md")
DOCS_INDEX_PATH = os.path.join(DOCS_DIR, "index.html")
DOCS_NOJEKYLL_PATH = os.path.join(DOCS_DIR, ".nojekyll")
HF_DATA_DIR = os.path.join(DIST_ROOT, "huggingface", "data")
KAGGLE_DIR = os.path.join(DIST_ROOT, "kaggle")

GITHUB_REPO_URL = "https://github.com/ashin005/chinese-lottery-open-data"
GITHUB_PAGES_URL = "https://ashin005.github.io/chinese-lottery-open-data/"
UPSTREAM_PORTAL = "https://1386668.com/open-data/"

TELEGRAPH_MIRRORS = [
    ("最新開獎記錄與近 15 期速查（繁簡雙語）", "https://telegra.ph/%E6%96%B0%E6%BE%B3%E5%85%AD%E5%90%88%E5%BD%A92026%E6%9C%80%E6%96%B0%E5%BC%80%E5%A5%96%E8%AE%B0%E5%BD%95%E6%B3%A2%E8%89%B2%E8%A1%A8%E4%B8%8E%E9%81%97%E6%BC%8F%E7%BB%9F%E8%AE%A1%E6%9B%B4%E6%96%B0%E8%87%B3%E7%AC%AC2026328%E6%9C%9F--%E7%B9%81%E7%B0%A1%E9%9B%99%E8%AA%9E%E6%95%B8%E6%93%9A-11-25"),
    ("2026 波色表與十二生肖號碼對照全表", "https://telegra.ph/2026%E5%85%AD%E5%90%88%E5%BD%A9%E6%B3%A2%E8%89%B2%E8%A1%A8%E5%85%A8%E8%A1%A8%E4%B8%8E%E5%8D%81%E4%BA%8C%E7%94%9F%E8%82%96%E5%8F%B7%E7%A0%81%E5%AF%B9%E7%85%A7%E8%A1%A8%E6%96%B0%E6%BE%B349%E7%A0%81%E7%BB%9F%E8%AE%A1--%E7%B9%81%E7%B0%A1%E9%9B%99%E8%AA%9E-11-25"),
    ("開放歷史開獎 CSV 數據集與免費網頁掛件", "https://telegra.ph/%E6%96%B0%E6%BE%B3%E5%85%AD%E5%90%88%E5%BD%A9%E5%A4%A7%E4%B9%90%E9%80%8F%E5%8F%8C%E8%89%B2%E7%90%83%E5%85%8D%E8%B4%B9%E5%8E%86%E5%8F%B2%E5%BC%80%E5%A5%96CSV%E6%95%B0%E6%8D%AE%E9%9B%86%E4%B8%8E%E7%BD%91%E9%A1%B5%E5%BC%80%E5%A5%96%E6%8C%82%E4%BB%B6%E9%96%8B%E6%94%BE%E6%95%B8%E6%93%9A%E8%88%87%E6%8E%9B%E4%BB%B6-11-25"),
    ("2026 特碼走勢與 49 碼遺漏冷熱統計", "https://telegra.ph/%E6%96%B0%E6%BE%B3%E5%85%AD%E5%90%88%E5%BD%A92026%E7%89%B9%E7%A0%81%E8%B5%B0%E5%8A%BF%E4%B8%8E49%E7%A0%81%E9%81%97%E6%BC%8F%E5%86%B7%E7%83%AD%E7%BB%9F%E8%AE%A1%E6%9B%B4%E6%96%B0%E8%87%B3%E7%AC%AC2026330%E6%9C%9F--%E7%89%B9%E7%A2%BC%E8%B5%B0%E5%8B%A2%E8%88%87%E9%81%BA%E6%BC%8F-11-26"),
    ("2026 特碼資料大全、年度歸檔與規則索引", "https://telegra.ph/2026%E6%96%B0%E6%BE%B3%E5%85%AD%E5%90%88%E5%BD%A9%E7%89%B9%E7%A0%81%E8%B5%84%E6%96%99%E5%A4%A7%E5%85%A8%E5%8E%86%E5%8F%B2%E5%BC%80%E5%A5%96%E5%BD%92%E6%A1%A3%E4%B8%8E%E7%8E%A9%E6%B3%95%E8%A7%84%E5%88%99%E7%B4%A2%E5%BC%95%E7%89%B9%E7%A2%BC%E8%B3%87%E6%96%99%E8%88%8749%E5%9C%96%E5%BA%AB-11-26"),
    ("澳門六合彩最新攪珠結果與歷史開獎記錄（純繁體數據中心）", "https://telegra.ph/2026-%E6%BE%B3%E9%96%80%E5%85%AD%E5%90%88%E5%BD%A9%E6%9C%80%E6%96%B0%E9%96%8B%E7%8D%8E%E7%B5%90%E6%9E%9C%E8%88%87%E5%8D%B3%E6%99%82%E6%AD%B7%E5%8F%B2%E8%A8%98%E9%8C%84%E6%9F%A5%E8%A9%A2%E7%B9%81%E9%AB%94%E6%95%B8%E6%93%9A%E4%B8%AD%E5%BF%83-12-09"),
    ("2026 馬年十二生肖號碼對照表與紅藍綠波色全表（純繁體）", "https://telegra.ph/2026-%E9%A6%AC%E5%B9%B4%E5%85%AD%E5%90%88%E5%BD%A9%E5%8D%81%E4%BA%8C%E7%94%9F%E8%82%96%E8%99%9F%E7%A2%BC%E8%A1%A8%E8%88%87%E7%B4%85%E8%97%8D%E7%B6%A0%E6%B3%A2%E8%89%B2%E5%B0%8D%E7%85%A7%E5%9C%9649-%E7%A2%BC%E5%85%A8%E8%A1%A8-12-09"),
    ("49 碼即時遺漏統計、膽拖複式計算與繁體開獎掛件指南", "https://telegra.ph/2026-%E5%85%AD%E5%90%88%E5%BD%A9-49-%E7%A2%BC%E5%8D%B3%E6%99%82%E9%81%BA%E6%BC%8F%E7%B5%B1%E8%A8%88%E8%A1%A8%E5%90%AB%E7%89%B9%E5%88%A5%E8%99%9F%E8%88%87%E7%89%B9%E7%A2%BC%E8%B5%B0%E5%8B%A2%E5%B7%A5%E5%85%B7-12-09"),
]

SOURCES = {
    "xinao-history.csv": "https://1386668.com/data/xinao-history.csv",
    "dlt-history.csv": "https://1386668.com/data/dlt-history.csv",
    "ssq-history.csv": "https://1386668.com/data/ssq-history.csv",
}

RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}
GREEN = {5, 6, 11, 16, 17, 21, 22, 27, 28, 32, 33, 38, 39, 43, 44, 49}
ZODIAC_ORDER_2026 = ["马", "蛇", "龙", "兔", "虎", "牛", "鼠", "猪", "狗", "鸡", "猴", "羊"]
SIMP_TO_TRAD_ZODIAC = {"马": "馬", "龙": "龍", "猪": "豬", "鸡": "雞"}

FORBIDDEN_TERMS = (
    "USDT",
    "收费",
    "包周",
    "包月",
    "充值",
    "投注",
    "购彩",
    "下注",
    "代理",
    "代充",
    "稳赚",
    "必中",
    "精准预测",
    "私聊领码",
    "收費",
    "儲值",
    "購彩",
    "穩賺",
    "精準預測",
)


def wave_cn(n: int) -> str:
    if n in RED:
        return "红波"
    if n in BLUE:
        return "蓝波"
    return "绿波"


def wave_trad(n: int) -> str:
    if n in RED:
        return "紅波"
    if n in BLUE:
        return "藍波"
    return "綠波"


def wave_en(n: int) -> str:
    if n in RED:
        return "Red"
    if n in BLUE:
        return "Blue"
    return "Green"


def wave_cls(n: int) -> str:
    if n in RED:
        return "ball-red"
    if n in BLUE:
        return "ball-blue"
    return "ball-green"


def trad_zodiac(z: str) -> str:
    return SIMP_TO_TRAD_ZODIAC.get(z.strip(), z.strip())


def fetch_all() -> None:
    os.makedirs(DATA_DIR, exist_ok=True)
    for fn, url in SOURCES.items():
        req = urllib.request.Request(url, headers={"User-Agent": "xinao-open-data-sync/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            raw = r.read().decode("utf-8-sig")
        raw = raw.replace("&nbsp;", "").replace("\r\n", "\n")
        with open(os.path.join(DATA_DIR, fn), "w", encoding="utf-8-sig", newline="\n") as fh:
            fh.write(raw)
        print(f"[fetch] {fn}: {len(raw)} chars")


def clean_local_csvs() -> None:
    for fn in SOURCES:
        p = os.path.join(DATA_DIR, fn)
        if os.path.exists(p):
            raw = open(p, encoding="utf-8-sig").read().replace("&nbsp;", "").replace("\r\n", "\n")
            with open(p, "w", encoding="utf-8-sig", newline="\n") as fh:
                fh.write(raw)


def load_csv(fn: str) -> list[dict[str, str]]:
    with open(os.path.join(DATA_DIR, fn), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def compute_stats(xinao_rows: list[dict[str, str]]) -> dict:
    rows_2026 = [r for r in xinao_rows if str(r.get("期号", "")).startswith("2026")]
    rows_horse = [r for r in xinao_rows if str(r.get("开奖日期", "")) >= "2026-03-01"]
    num_zodiac: dict[int, str] = {}
    tm_freq: Counter[int] = Counter()
    all_freq: Counter[int] = Counter()
    for r in rows_2026:
        tm = int(r["特码"])
        tm_freq[tm] += 1
        all_freq[tm] += 1
        for i in range(1, 7):
            all_freq[int(r[f"平码{i}"])] += 1
    for r in rows_horse:
        tm = int(r["特码"])
        if r.get("特码生肖"):
            num_zodiac[tm] = r["特码生肖"].strip()
        pms = [int(r[f"平码{i}"]) for i in range(1, 7)]
        pzs = (r.get("平码生肖") or "").strip().split()
        for n, pz in zip(pms, pzs):
            num_zodiac.setdefault(n, pz)

    last_seen: dict[int, int] = {}
    for idx, r in enumerate(xinao_rows):
        tm = int(r["特码"])
        if tm not in last_seen:
            last_seen[tm] = idx
    om_top10 = sorted(((n, last_seen.get(n, len(xinao_rows))) for n in range(1, 50)), key=lambda x: (-x[1], x[0]))[:10]

    z_to_nums: dict[str, list[int]] = {z: [] for z in ZODIAC_ORDER_2026}
    for n in range(1, 50):
        z = num_zodiac.get(n, "")
        if z in z_to_nums:
            z_to_nums[z].append(n)

    return {
        "rows_2026": rows_2026,
        "rows_horse": rows_horse,
        "num_zodiac": num_zodiac,
        "tm_freq": tm_freq,
        "all_freq": all_freq,
        "om_top8": om_top10[:8],
        "om_top10": om_top10,
        "z_to_nums": z_to_nums,
    }


def build_zodiac_wave_csv(xinao_rows: list[dict[str, str]], st: dict) -> None:
    out_path = os.path.join(DATA_DIR, "zodiac-wave-2026.csv")
    with open(out_path, "w", encoding="utf-8-sig", newline="\n") as f:
        w = csv.writer(f)
        w.writerow(["number", "wave_cn", "wave_en", "zodiac_2026", "parity", "size", "tail", "special_freq_2026", "total_freq_2026"])
        for n in range(1, 50):
            w.writerow([
                f"{n:02d}",
                wave_cn(n),
                wave_en(n),
                st["num_zodiac"].get(n, ""),
                "单" if n % 2 == 1 else "双",
                "大" if n >= 25 else "小",
                n % 10,
                st["tm_freq"].get(n, 0),
                st["all_freq"].get(n, 0),
            ])
    print(f"[gen] zodiac-wave-2026.csv ({len(st['rows_2026'])} issues in 2026)")


def sync_mirror_csvs() -> None:
    csv_names = ("xinao-history.csv", "dlt-history.csv", "ssq-history.csv", "zodiac-wave-2026.csv")
    for target_dir in (HF_DATA_DIR, KAGGLE_DIR):
        if os.path.isdir(target_dir):
            for fn in csv_names:
                src = os.path.join(DATA_DIR, fn)
                if os.path.isfile(src):
                    shutil.copy2(src, os.path.join(target_dir, fn))
            print(f"[mirror] synced 4 CSVs -> {target_dir}")


def update_readme_blocks(xinao: list[dict[str, str]], dlt: list[dict[str, str]], ssq: list[dict[str, str]], st: dict) -> None:
    if not xinao:
        return
    latest = xinao[0]
    tm = int(latest["特码"])
    pm = " ".join(f"{int(latest[f'平码{i}']):02d}" for i in range(1, 7))
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    dlt_head = f"第 `{dlt[0]['期号']}` 期（{dlt[0]['开奖日期']}）" if dlt else "-"
    ssq_head = f"第 `{ssq[0]['期号']}` 期（{ssq[0]['开奖日期']}）" if ssq else "-"

    recent10_md = [
        "",
        "| 期号 | 开奖日期 | 平码 1–6 | 特码 | 生肖 · 波色 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in xinao[:10]:
        r_pm = " ".join(f"{int(r[f'平码{i}']):02d}" for i in range(1, 7))
        r_tm = int(r["特码"])
        recent10_md.append(
            f"| [{r['期号']}](https://1386668.com/history/{r['期号']}/) | {r['开奖日期']} | `{r_pm}` | **`{r_tm:02d}`** | {r['特码生肖']} · {wave_cn(r_tm)} |"
        )

    zodiac_rows = [
        f"- **{z}**（{len(st['z_to_nums'][z])}码）：`{' '.join(f'{n:02d}' for n in st['z_to_nums'][z])}`"
        for z in ZODIAC_ORDER_2026
    ]
    om_line = "、".join(f"`{n:02d}`({gap}期)" for n, gap in st["om_top8"])

    if os.path.exists(README_PATH):
        block = "\n".join([
            "<!-- LIVE_STATS_START -->",
            f"- **数据最后同步**：`{now_utc}`",
            f"- **新澳门六合彩**（`data/xinao-history.csv`）：共 **{len(xinao)}** 期（{xinao[-1]['开奖日期']} 至 {latest['开奖日期']}），最新第 [`{latest['期号']}`](https://1386668.com/history/{latest['期号']}/) 期：`{pm}` + 特码 **`{tm:02d}`（{latest['特码生肖']} · {wave_cn(tm)}）**",
            f"- **超级大乐透**（`data/dlt-history.csv`）：共 **{len(dlt)}** 期，最新 {dlt_head}",
            f"- **福彩双色球**（`data/ssq-history.csv`）：共 **{len(ssq)}** 期，最新 {ssq_head}",
            f"- **当前特码遗漏 Top 8**：{om_line}（完整遗漏统计：[tools/omission/](https://1386668.com/tools/omission/)）",
            "",
            "### 2026 丙午马年十二生肖 49 码参考表",
            *zodiac_rows,
            "",
            "### 近 10 期开奖记录预览",
            *recent10_md,
            "<!-- LIVE_STATS_END -->",
        ])
        txt = open(README_PATH, encoding="utf-8").read()
        new_txt = re.sub(r"<!-- LIVE_STATS_START -->.*?<!-- LIVE_STATS_END -->", block, txt, flags=re.S)
        open(README_PATH, "w", encoding="utf-8", newline="\n").write(new_txt)
        print(f"[readme] updated README.md for issue {latest['期号']}")

    if os.path.exists(README_TW_PATH):
        om_tw = "、".join(f"`{n:02d}`({gap}期)" for n, gap in st["om_top8"])
        block_tw = "\n".join([
            "<!-- LIVE_STATS_START -->",
            f"- **數據最後同步**：`{now_utc}`",
            f"- **新澳門六合彩**（`data/xinao-history.csv`）：共 **{len(xinao)}** 期（{xinao[-1]['开奖日期']} 至 {latest['开奖日期']}），最新第 [`{latest['期号']}`](https://1386668.com/history/{latest['期号']}/) 期：`{pm}` + 特碼 **`{tm:02d}`（{trad_zodiac(latest['特码生肖'])} · {wave_trad(tm)}）**",
            f"- **超級大樂透**（`data/dlt-history.csv`）：共 **{len(dlt)}** 期，最新 {dlt_head}",
            f"- **福彩雙色球**（`data/ssq-history.csv`）：共 **{len(ssq)}** 期，最新 {ssq_head}",
            f"- **當前特碼遺漏 Top 8**：{om_tw}（完整統計：[繁體遺漏總表](https://1386668.com/zh-hant/tools/omission/)）",
            "<!-- LIVE_STATS_END -->",
        ])
        txt_tw = open(README_TW_PATH, encoding="utf-8").read()
        new_txt_tw = re.sub(r"<!-- LIVE_STATS_START -->.*?<!-- LIVE_STATS_END -->", block_tw, txt_tw, flags=re.S)
        open(README_TW_PATH, "w", encoding="utf-8", newline="\n").write(new_txt_tw)
        print(f"[readme] updated README.zh-TW.md for issue {latest['期号']}")


def build_pages_portal(xinao: list[dict[str, str]], dlt: list[dict[str, str]], ssq: list[dict[str, str]], st: dict) -> None:
    """Generate clean bilingual GitHub Pages portal at docs/index.html (+ .nojekyll)."""
    os.makedirs(DOCS_DIR, exist_ok=True)
    with open(DOCS_NOJEKYLL_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("")

    latest = xinao[0]
    tm = int(latest["特码"])
    pms = [int(latest[f"平码{i}"]) for i in range(1, 7)]
    pzs = (latest.get("平码生肖") or "").strip().split()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    latest_date = latest["开奖日期"]
    latest_issue = latest["期号"]

    # Build latest draw colored ball chips
    ball_html = []
    for idx, n in enumerate(pms):
        z = trad_zodiac(pzs[idx]) if idx < len(pzs) else trad_zodiac(st["num_zodiac"].get(n, ""))
        ball_html.append(
            f'<span class="ball {wave_cls(n)}">{n:02d}<small>{html.escape(z)}</small></span>'
        )
    ball_html.append('<span class="ball-sep">+</span>')
    ball_html.append(
        f'<span class="ball {wave_cls(tm)} ball-sp">{tm:02d}<small>{html.escape(trad_zodiac(latest["特码生肖"]))}</small></span>'
    )
    balls_str = "".join(ball_html)

    # Recent 15 rows HTML
    recent_rows_html = []
    for r in xinao[:15]:
        r_tm = int(r["特码"])
        r_pm = " ".join(f"{int(r[f'平码{i}']):02d}" for i in range(1, 7))
        z_t = trad_zodiac(r["特码生肖"])
        recent_rows_html.append(
            f'<tr><td><a href="https://1386668.com/history/{html.escape(r["期号"])}/" rel="noopener">{html.escape(r["期号"])}</a></td>'
            f'<td>{html.escape(r["开奖日期"])}</td>'
            f'<td class="mono">{r_pm}</td>'
            f'<td><strong class="tag {wave_cls(r_tm)}">{r_tm:02d}</strong></td>'
            f'<td>{html.escape(z_t)} · {wave_trad(r_tm)}</td></tr>'
        )

    # 2026 Zodiac table HTML
    zodiac_cards_html = []
    for z in ZODIAC_ORDER_2026:
        nums = st["z_to_nums"].get(z, [])
        zt = trad_zodiac(z)
        label = f"{zt}" if zt == z else f"{zt} / {z}"
        chips = " ".join(f'<span class="mini-ball {wave_cls(n)}">{n:02d}</span>' for n in nums)
        zodiac_cards_html.append(
            f'<div class="z-card"><div class="z-head"><strong>{html.escape(label)}</strong><span>{len(nums)} 碼</span></div><div class="z-nums">{chips}</div></div>'
        )

    # Top 10 Omission rows
    om_rows_html = []
    for rank, (n, gap) in enumerate(st["om_top10"], 1):
        zt = trad_zodiac(st["num_zodiac"].get(n, ""))
        om_rows_html.append(
            f'<tr><td>#{rank}</td><td><a href="https://1386668.com/numbers/{n:02d}/" rel="noopener"><strong class="tag {wave_cls(n)}">{n:02d}</strong></a></td>'
            f'<td>{html.escape(zt)} · {wave_trad(n)}</td><td><strong>{gap}</strong> 期</td></tr>'
        )

    # Wave lists
    red_str = ", ".join(f"{n:02d}" for n in sorted(RED))
    blue_str = ", ".join(f"{n:02d}" for n in sorted(BLUE))
    green_str = ", ".join(f"{n:02d}" for n in sorted(GREEN))

    # Telegraph mirror list
    tg_links_html = "\n".join(
        f'          <li><a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(lbl)}</a></li>'
        for lbl, u in TELEGRAPH_MIRRORS
    )

    ld_json = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "WebPage",
                "name": f"Open Chinese Lottery Historical Datasets（2020–2026）· 第 {latest_issue} 期公開數據門戶",
                "url": GITHUB_PAGES_URL,
                "dateModified": now_iso,
                "inLanguage": ["zh-Hant", "zh-Hans", "en"],
                "isPartOf": {"@type": "WebSite", "name": "XINAO Open Data Center", "url": UPSTREAM_PORTAL},
            },
            {
                "@type": "Dataset",
                "name": "Open Chinese Lottery Historical Draw Datasets (2020–2026 UTF-8 CSV)",
                "description": f"Daily-updated public historical draw UTF-8 CSV archive covering New Macau Mark Six ({len(xinao)} draws through {latest_date}), Super Lotto DLT ({len(dlt)} draws), and Double Color Ball SSQ ({len(ssq)} draws), plus 2026 Chinese Zodiac & Wave reference table.",
                "url": GITHUB_PAGES_URL,
                "sameAs": [GITHUB_REPO_URL, UPSTREAM_PORTAL],
                "license": "https://creativecommons.org/licenses/by/4.0/",
                "dateModified": now_iso,
                "creator": {"@type": "Organization", "name": "XINAO Open Data Center (新澳AI智算)", "url": "https://1386668.com/"},
                "distribution": [
                    {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": "https://raw.githubusercontent.com/ashin005/chinese-lottery-open-data/main/data/xinao-history.csv"},
                    {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": "https://raw.githubusercontent.com/ashin005/chinese-lottery-open-data/main/data/zodiac-wave-2026.csv"},
                    {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": "https://raw.githubusercontent.com/ashin005/chinese-lottery-open-data/main/data/dlt-history.csv"},
                    {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": "https://raw.githubusercontent.com/ashin005/chinese-lottery-open-data/main/data/ssq-history.csv"},
                ],
            },
        ],
    }, ensure_ascii=False)

    page_html = f"""<!doctype html>
<html lang="zh-Hant">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>公開歷史開獎數據集門戶（2020–2026 UTF-8 CSV）· 2026 馬年生肖與波色參考 | Open Chinese Lottery Datasets</title>
  <meta name="description" content="每日自動同步的公開歷史開獎 UTF-8 CSV 開放數據集（新澳門六合彩 {len(xinao)} 期、超級大樂透 {len(dlt)} 期、雙色球 {len(ssq)} 期），附 2026 馬年十二生肖 49 碼對照表、紅藍綠波色表、最新第 {latest_issue} 期快照與 CC BY 4.0 直連下載。">
  <link rel="canonical" href="{GITHUB_PAGES_URL}">
  <meta property="og:title" content="Open Chinese Lottery Historical Datasets（2020–2026）· 第 {latest_issue} 期同步">
  <meta property="og:description" content="繁簡雙語公開歷史開獎 CSV 數據集、2026 馬年生肖表、紅藍綠波色表與統計工具索引（CC BY 4.0）。">
  <meta property="og:type" content="website">
  <meta property="og:url" content="{GITHUB_PAGES_URL}">
  <script type="application/ld+json">{ld_json}</script>
  <style>
    :root {{ --bg:#f8fafc; --card:#ffffff; --ink:#0f172a; --muted:#475569; --line:#e2e8f0; --brand:#0f766e; --brand-bg:#f0fdfa; --red:#dc2626; --blue:#2563eb; --green:#16a34a; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans TC","PingFang SC","Microsoft YaHei",sans-serif; background:var(--bg); color:var(--ink); line-height:1.65; }}
    .wrap {{ max-width:1040px; margin:0 auto; padding:24px 18px 56px; }}
    header.hero {{ background:linear-gradient(135deg,#0f172a,#0f766e); color:#fff; border-radius:18px; padding:28px 24px; margin-bottom:22px; }}
    header.hero h1 {{ margin:0 0 10px; font-size:clamp(22px,3.2vw,30px); line-height:1.3; }}
    header.hero p {{ margin:0 0 14px; color:#cbd5e1; font-size:15px; }}
    .badges {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:16px; }}
    .badge {{ display:inline-block; padding:4px 10px; border-radius:999px; font-size:12px; font-weight:600; background:rgba(255,255,255,.14); color:#f8fafc; text-decoration:none; border:1px solid rgba(255,255,255,.22); }}
    .badge:hover {{ background:rgba(255,255,255,.24); }}
    .cta-row {{ display:flex; flex-wrap:wrap; gap:10px; }}
    .btn {{ display:inline-block; padding:9px 15px; border-radius:10px; font-size:14px; font-weight:700; text-decoration:none; }}
    .btn-primary {{ background:#14b8a6; color:#042f2e; }}
    .btn-ghost {{ background:rgba(255,255,255,.12); color:#fff; border:1px solid rgba(255,255,255,.25); }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(280px,1fr)); gap:16px; margin-bottom:20px; }}
    .card {{ background:var(--card); border:1px solid var(--line); border-radius:14px; padding:20px; margin-bottom:20px; box-shadow:0 1px 3px rgba(15,23,42,.04); }}
    .card h2 {{ margin:0 0 12px; font-size:19px; color:var(--ink); border-left:4px solid var(--brand); padding-left:10px; }}
    .card h3 {{ margin:14px 0 8px; font-size:15px; color:var(--brand); }}
    .balls {{ display:flex; flex-wrap:wrap; align-items:center; gap:10px; margin:14px 0; }}
    .ball {{ display:inline-flex; flex-direction:column; align-items:center; justify-content:center; width:48px; height:48px; border-radius:50%; color:#fff; font-weight:800; font-size:16px; line-height:1.05; }}
    .ball small {{ font-size:11px; font-weight:500; opacity:.95; }}
    .ball-sp {{ box-shadow:0 0 0 3px #f59e0b; }}
    .ball-sep {{ font-size:20px; font-weight:800; color:var(--muted); }}
    .ball-red {{ background:var(--red); }}
    .ball-blue {{ background:var(--blue); }}
    .ball-green {{ background:var(--green); }}
    .tag {{ display:inline-block; padding:2px 8px; border-radius:999px; color:#fff; font-size:13px; }}
    .mini-ball {{ display:inline-block; padding:2px 7px; border-radius:6px; color:#fff; font-size:12px; font-weight:700; margin:2px 2px 2px 0; }}
    .z-grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(160px,1fr)); gap:10px; }}
    .z-card {{ border:1px solid var(--line); border-radius:10px; padding:10px 12px; background:#f8fafc; }}
    .z-head {{ display:flex; justify-content:space-between; font-size:14px; margin-bottom:6px; }}
    .z-head span {{ color:var(--muted); font-size:12px; }}
    table {{ width:100%; border-collapse:collapse; font-size:14px; }}
    th,td {{ padding:9px 10px; border-bottom:1px solid var(--line); text-align:left; }}
    th {{ background:#f1f5f9; color:#334155; font-weight:700; }}
    .mono {{ font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
    .links-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:14px; }}
    .links-grid ul {{ margin:6px 0 0; padding-left:18px; }}
    .links-grid li {{ margin:5px 0; font-size:14px; }}
    a {{ color:#0f766e; text-decoration:none; }}
    a:hover {{ text-decoration:underline; }}
    .kpi {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:12px; margin-bottom:14px; }}
    .kpi-box {{ background:var(--brand-bg); border:1px solid #ccfbf1; border-radius:10px; padding:12px 14px; }}
    .kpi-box strong {{ display:block; font-size:20px; color:#0f766e; }}
    .kpi-box span {{ font-size:12px; color:var(--muted); }}
    footer {{ margin-top:26px; font-size:13px; color:var(--muted); text-align:center; border-top:1px solid var(--line); padding-top:18px; }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div class="badges">
        <span class="badge">CC BY 4.0 Open Dataset</span>
        <span class="badge">UTF-8 CSV · 每日自動同步</span>
        <span class="badge">繁簡雙語 / Bilingual</span>
        <span class="badge">最後更新：{html.escape(now_utc)}</span>
      </div>
      <h1>公開歷史開獎開放數據集（2020–2026）<br>Open Chinese Lottery Historical Datasets</h1>
      <p>面向機率統計教學、隨機性檢驗、時間序列視覺化與開放數據研究的每日自動同步 UTF-8 CSV 存檔（新澳門六合彩 / 超級大樂透 / 福彩雙色球），由新澳AI智算開放數據中心維護。</p>
      <div class="cta-row">
        <a class="btn btn-primary" href="https://1386668.com/zh-hant/open-data/" rel="noopener">繁體開放數據中心（31 頁專區）</a>
        <a class="btn btn-ghost" href="https://1386668.com/open-data/" rel="noopener">简体开放数据与在线工具</a>
        <a class="btn btn-ghost" href="{GITHUB_REPO_URL}" rel="noopener">GitHub 源碼與 CSV 倉庫</a>
      </div>
    </header>

    <section class="card">
      <h2>最新攪珠快照 / 最新开奖快照（第 {html.escape(latest_issue)} 期 · {html.escape(latest_date)}）</h2>
      <div class="kpi">
        <div class="kpi-box"><strong>{len(xinao):,} 期</strong><span>新澳門六合彩（{html.escape(xinao[-1]['开奖日期'])} – {html.escape(latest_date)}）</span></div>
        <div class="kpi-box"><strong>{len(dlt):,} 期</strong><span>超級大樂透（最新第 {html.escape(dlt[0]['期号'] if dlt else '-')} 期）</span></div>
        <div class="kpi-box"><strong>{len(ssq):,} 期</strong><span>福彩雙色球（最新第 {html.escape(ssq[0]['期号'] if ssq else '-')} 期）</span></div>
        <div class="kpi-box"><strong>49 碼全屬性</strong><span>2026 丙午馬年生肖 · 紅藍綠波色</span></div>
      </div>
      <div class="balls" aria-label="第 {html.escape(latest_issue)} 期開獎號碼">{balls_str}</div>
      <p style="font-size:14px;color:var(--muted);margin:6px 0 0;">
        落球順序平碼：<span class="mono">{' '.join(f'{n:02d}' for n in pms)}</span> ＋ 特別號 <strong>{tm:02d}（{html.escape(trad_zodiac(latest['特码生肖']))} · {wave_trad(tm)}）</strong> ·
        <a href="https://1386668.com/history/{html.escape(latest_issue)}/" rel="noopener">檢視第 {html.escape(latest_issue)} 期完整統計</a> ｜
        <a href="https://1386668.com/zh-hant/latest/" rel="noopener">繁體即時開獎頁</a> ｜
        <a href="https://1386668.com/zh-hant/live/" rel="noopener">21:32 開獎倒計時與回放</a>
      </p>
    </section>

    <section class="card">
      <h2>免費 UTF-8 CSV 開放數據集直連下載（CC BY 4.0）</h2>
      <table>
        <thead><tr><th>檔案名稱</th><th>資料範圍與期數</th><th>GitHub Raw 下載</th><th>源站高速直連</th></tr></thead>
        <tbody>
          <tr><td class="mono">data/xinao-history.csv</td><td>新澳門六合彩 2020–2026（{len(xinao):,} 期）</td><td><a href="https://raw.githubusercontent.com/ashin005/chinese-lottery-open-data/main/data/xinao-history.csv">Raw CSV</a></td><td><a href="https://1386668.com/data/xinao-history.csv" rel="noopener">1386668.com CSV</a></td></tr>
          <tr><td class="mono">data/zodiac-wave-2026.csv</td><td>2026 馬年 01–49 碼波色/生肖/頻次映射表</td><td><a href="https://raw.githubusercontent.com/ashin005/chinese-lottery-open-data/main/data/zodiac-wave-2026.csv">Raw CSV</a></td><td><a href="https://1386668.com/zh-hant/zodiac-table/" rel="noopener">在線圖表頁</a></td></tr>
          <tr><td class="mono">data/dlt-history.csv</td><td>體彩超級大樂透全量歷史（{len(dlt):,} 期）</td><td><a href="https://raw.githubusercontent.com/ashin005/chinese-lottery-open-data/main/data/dlt-history.csv">Raw CSV</a></td><td><a href="https://1386668.com/data/dlt-history.csv" rel="noopener">1386668.com CSV</a></td></tr>
          <tr><td class="mono">data/ssq-history.csv</td><td>福彩雙色球全量歷史（{len(ssq):,} 期）</td><td><a href="https://raw.githubusercontent.com/ashin005/chinese-lottery-open-data/main/data/ssq-history.csv">Raw CSV</a></td><td><a href="https://1386668.com/data/ssq-history.csv" rel="noopener">1386668.com CSV</a></td></tr>
        </tbody>
      </table>
    </section>

    <section class="card">
      <h2>2026 丙午馬年十二生肖 49 碼與紅藍綠波色對照表</h2>
      <div class="z-grid">{"".join(zodiac_cards_html)}</div>
      <h3>紅波（17 碼）· 藍波（16 碼）· 綠波（16 碼）</h3>
      <p style="font-size:13.5px;margin:4px 0;"><strong style="color:var(--red);">紅波：</strong><span class="mono">{red_str}</span></p>
      <p style="font-size:13.5px;margin:4px 0;"><strong style="color:var(--blue);">藍波：</strong><span class="mono">{blue_str}</span></p>
      <p style="font-size:13.5px;margin:4px 0;"><strong style="color:var(--green);">綠波：</strong><span class="mono">{green_str}</span></p>
      <p style="font-size:13.5px;margin:10px 0 0;">
        高清視覺矢量圖：<a href="https://1386668.com/charts/zodiac-card-2026-zh-hant.svg" rel="noopener">2026 繁體生肖卡 SVG</a> ｜
        <a href="https://1386668.com/charts/wave-card-2026.svg" rel="noopener">2026 波色表 SVG</a> ｜
        <a href="https://1386668.com/charts/five-elements-2026.svg" rel="noopener">五行 49 碼圖 SVG</a>
      </p>
    </section>

    <div class="grid">
      <section class="card" style="margin-bottom:0;">
        <h2>近 15 期歷史開獎紀錄</h2>
        <table>
          <thead><tr><th>期號</th><th>日期</th><th>平碼 1–6</th><th>特碼</th><th>生肖 · 波色</th></tr></thead>
          <tbody>{"".join(recent_rows_html)}</tbody>
        </table>
      </section>
      <section class="card" style="margin-bottom:0;">
        <h2>當前特碼未開遺漏 Top 10</h2>
        <table>
          <thead><tr><th>排名</th><th>號碼</th><th>屬性</th><th>連續未開</th></tr></thead>
          <tbody>{"".join(om_rows_html)}</tbody>
        </table>
        <p style="font-size:13.5px;margin-top:12px;">
          完整 49 碼互動排序：<a href="https://1386668.com/zh-hant/tools/omission/" rel="noopener">繁體遺漏總表</a> ｜
          <a href="https://1386668.com/tools/omission/" rel="noopener">简体遗漏总表</a>
        </p>
      </section>
    </div>

    <section class="card" style="margin-top:20px;">
      <h2>源站互動工具索引（繁體 31 頁 / 簡體全量 / Telegraph 鏡像）</h2>
      <div class="links-grid">
        <div>
          <h3>繁體中文核心工具（zh-Hant · 31 頁）</h3>
          <ul>
            <li><a href="https://1386668.com/zh-hant/" rel="noopener">繁體開獎與數據工具總覽</a></li>
            <li><a href="https://1386668.com/zh-hant/latest/" rel="noopener">今晚最新攪珠開獎結果查詢</a></li>
            <li><a href="https://1386668.com/zh-hant/live/" rel="noopener">21:32 開獎倒計時與落球回放</a></li>
            <li><a href="https://1386668.com/zh-hant/zodiac-table/" rel="noopener">2026 馬年生肖號碼表與高清圖</a></li>
            <li><a href="https://1386668.com/zh-hant/tools/wave-table/" rel="noopener">2026 波色表全表（紅藍綠波）</a></li>
            <li><a href="https://1386668.com/zh-hant/tools/omission/" rel="noopener">49 碼即時遺漏統計表（含特別號）</a></li>
            <li><a href="https://1386668.com/zh-hant/tools/dantuo-calc/" rel="noopener">膽拖與複式注數組合計算器</a></li>
            <li><a href="https://1386668.com/zh-hant/pingte/" rel="noopener">平特一肖統計與客觀機率基線</a></li>
            <li><a href="https://1386668.com/zh-hant/widgets/" rel="noopener">免費繁體網頁開獎掛件（iframe）</a></li>
            <li><a href="https://1386668.com/llms-zh-hant.txt" rel="noopener">繁體 AI / LLM 數據索引（llms-zh-hant.txt）</a></li>
          </ul>
        </div>
        <div>
          <h3>简体中文工具与开放接口（zh-Hans）</h3>
          <ul>
            <li><a href="https://1386668.com/latest/" rel="noopener">今日最新开奖结果与近 30 期</a></li>
            <li><a href="https://1386668.com/live/" rel="noopener">21:32 开奖实况倒计时与回放</a></li>
            <li><a href="https://1386668.com/history/" rel="noopener">历史开奖记录（落球序 / 大小序）</a></li>
            <li><a href="https://1386668.com/zodiac-table/" rel="noopener">2026 马年生肖号码表与高清图</a></li>
            <li><a href="https://1386668.com/tools/wave-table/" rel="noopener">2026 六合彩波色表全表</a></li>
            <li><a href="https://1386668.com/tools/omission/" rel="noopener">49 码实时遗漏与最大连漏总表</a></li>
            <li><a href="https://1386668.com/tools/dantuo-calc/" rel="noopener">复式与胆拖注数速查计算器</a></li>
            <li><a href="https://1386668.com/pingte/" rel="noopener">平特一肖统计与概率基线</a></li>
            <li><a href="https://1386668.com/data-download/" rel="noopener">全站 CSV 历史归档下载页</a></li>
            <li><a href="https://1386668.com/llms.txt" rel="noopener">AI 搜索机器可读索引（llms.txt）</a></li>
          </ul>
        </div>
        <div>
          <h3>Telegraph 公開數據鏡像（telegra.ph）</h3>
          <ul>
{tg_links_html}
          </ul>
          <h3>開源協作與引用規範</h3>
          <ul>
            <li><a href="{GITHUB_REPO_URL}" rel="noopener">GitHub 倉庫：ashin005/chinese-lottery-open-data</a></li>
            <li><a href="{GITHUB_REPO_URL}/blob/main/LICENSE" rel="noopener">授權條款：CC BY 4.0 International</a></li>
            <li><a href="https://1386668.com/feed.xml" rel="noopener">每日開獎 RSS 2.0 訂閱源</a></li>
          </ul>
        </div>
      </div>
    </section>

    <footer>
      <p><strong>研究邊界與免責聲明 / Research Disclaimer：</strong>每期開獎皆屬獨立隨機事件，本開放數據集與所有歷史頻次、遺漏期數、和值跨度指標僅供資料科學教學、隨機性檢驗與公開歸檔核對，絕不構成亦無法預測未來結果。</p>
      <p>Licensed under <a href="https://creativecommons.org/licenses/by/4.0/" rel="noopener">CC BY 4.0</a> · Upstream: <a href="{UPSTREAM_PORTAL}" rel="noopener">XINAO Open Data Center (1386668.com)</a> · Updated {html.escape(now_utc)}</p>
    </footer>
  </div>
</body>
</html>
"""
    with open(DOCS_INDEX_PATH, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(page_html)
    print(f"[pages] generated docs/index.html ({len(page_html.encode('utf-8'))} bytes, issue={latest_issue})")


def assert_clean_content() -> None:
    targets = [
        README_PATH,
        README_TW_PATH,
        DOCS_INDEX_PATH,
        os.path.join(ROOT, "scripts", "analyze_stats.py"),
    ]
    for path in targets:
        if not os.path.isfile(path):
            continue
        txt = open(path, encoding="utf-8").read()
        hits = [term for term in FORBIDDEN_TERMS if term.lower() in txt.lower()]
        assert not hits, f"合规检查失败 {path}: 命中敏感词 {hits}"
    print("[compliance] clean check passed (0 forbidden terms)")


def main() -> int:
    if "--fetch" in sys.argv:
        fetch_all()
    else:
        clean_local_csvs()
    xinao = load_csv("xinao-history.csv")
    dlt = load_csv("dlt-history.csv")
    ssq = load_csv("ssq-history.csv")
    st = compute_stats(xinao)
    build_zodiac_wave_csv(xinao, st)
    update_readme_blocks(xinao, dlt, ssq, st)
    build_pages_portal(xinao, dlt, ssq, st)
    sync_mirror_csvs()
    assert_clean_content()
    return 0


if __name__ == "__main__":
    sys.exit(main())
