#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""analyze_stats.py — 公开历史开奖数据客观统计演示脚本（仅依赖 Python 标准库）。

用途：读取本地 data/xinao-history.csv，打印全量期数、最新一期开奖明细、
波色频率统计、当前遗漏最长前 10 个号码，以及 2026 丙午马年十二生肖 49 码分布校验。
"""

from __future__ import annotations

import csv
import os
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(ROOT, "data", "xinao-history.csv")

RED = {1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35, 40, 45, 46}
BLUE = {3, 4, 9, 10, 14, 15, 20, 25, 26, 31, 36, 37, 41, 42, 47, 48}


def wave_cn(n: int) -> str:
    if n in RED:
        return "红波"
    if n in BLUE:
        return "蓝波"
    return "绿波"


def main() -> int:
    if not os.path.isfile(CSV_PATH):
        print(f"未找到数据文件：{CSV_PATH}", file=sys.stderr)
        return 1

    with open(CSV_PATH, encoding="utf-8-sig", newline="") as fh:
        rows = list(csv.DictReader(fh))

    if not rows:
        print("CSV 为空", file=sys.stderr)
        return 1

    latest = rows[0]
    oldest = rows[-1]
    pms = " ".join(f"{int(latest[f'平码{i}']):02d}" for i in range(1, 7))
    tm = int(latest["特码"])

    wave_all = Counter(wave_cn(int(r["特码"])) for r in rows)
    last_seen = {}
    for idx, r in enumerate(rows):
        n = int(r["特码"])
        if n not in last_seen:
            last_seen[n] = idx
    om_top10 = sorted(((n, last_seen.get(n, len(rows))) for n in range(1, 50)), key=lambda x: (-x[1], x[0]))[:10]

    horse_rows = [r for r in rows if str(r.get("开奖日期", "")) >= "2026-03-01"]
    zodiac_map: dict[str, set[int]] = {}
    for r in horse_rows:
        zodiac_map.setdefault(r["特码生肖"].strip(), set()).add(int(r["特码"]))
        for i, z in zip(range(1, 7), (r.get("平码生肖") or "").split()):
            zodiac_map.setdefault(z.strip(), set()).add(int(r[f"平码{i}"]))

    print(f"全量历史期数：{len(rows)} 期（{oldest['开奖日期']} 至 {latest['开奖日期']}）")
    print(f"最新第 {latest['期号']} 期（{latest['开奖日期']}）：平码 {pms} + 特码 {tm:02d}（{latest['特码生肖']} · {wave_cn(tm)}）")
    print(f"全历史特码波色分布：红波 {wave_all['红波']} 次 | 蓝波 {wave_all['蓝波']} 次 | 绿波 {wave_all['绿波']} 次")
    print("当前特码遗漏最长 Top 10：")
    for rank, (n, gap) in enumerate(om_top10, 1):
        print(f"  {rank:2d}. {n:02d}号（{wave_cn(n)}）：遗漏 {gap} 期")
    print(f"2026 丙午马年（{len(horse_rows)} 期样本）已验证生肖覆盖数：{len(zodiac_map)} 肖 / {sum(len(v) for v in zodiac_map.values())} 码")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
