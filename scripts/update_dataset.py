#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""update_dataset.py — 拉取并清洗公开开奖 CSV（新澳六合彩 / 超级大乐透 / 福彩双色球），
生成 2026 波色生肖对照表 CSV，同步更新 README.md / README.zh-TW.md / huggingface / kaggle，
并执行零敏感词合规自检。

数据源：https://1386668.com/open-data/
"""
from __future__ import annotations

import csv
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
README_PATH = os.path.join(ROOT, "README.md")
README_TW_PATH = os.path.join(ROOT, "README.zh-TW.md")
HF_DATA_DIR = os.path.join(DIST_ROOT, "huggingface", "data")
KAGGLE_DIR = os.path.join(DIST_ROOT, "kaggle")

SOURCES = {
    "xinao-history.csv": "https://1386668.com/data/xinao-history.csv",
    "dlt-history.csv": "https://1386668.com/data/dlt-history.csv",
    "ssq-history.csv": "https://1386668.com/data/ssq-history.csv",
}

RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}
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
    om_top8 = sorted(((n, last_seen.get(n, len(xinao_rows))) for n in range(1, 50)), key=lambda x: (-x[1], x[0]))[:8]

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
        "om_top8": om_top8,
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


def assert_clean_content() -> None:
    targets = [README_PATH, README_TW_PATH, os.path.join(ROOT, "scripts", "analyze_stats.py")]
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
    sync_mirror_csvs()
    assert_clean_content()
    return 0


if __name__ == "__main__":
    sys.exit(main())
