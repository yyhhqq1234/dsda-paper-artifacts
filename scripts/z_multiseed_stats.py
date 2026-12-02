#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""z_multiseed_stats.py — 五种子统计聚合（读各种子 _backtest/summary.tsv）

目的：论文 Table 2 报 82.5 ± 1.4（5 种子）。本脚本把各种子同一 checkpoint 的
准确率汇总，算均值、样本标准差（ddof=1）、95% 置信区间（t 分布），
并与论文值对照，判定精度声明是否成立。

用法：
  python z_multiseed_stats.py --seeds 7 11 42 128 256 --pick ckpt-200
  python z_multiseed_stats.py --seeds 7 11 42 128 256 --pick final
  python z_multiseed_stats.py --seeds 7 11 42 128 256 --pick best

--pick best 时取每个种子准确率最高的 checkpoint（用于"最优种子最优步数"上界估计）。
"""
from __future__ import annotations

import argparse
import io
import json
import math
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_SCRIPTS_DIR)
_STANDALONE_LOGS = os.path.join(_REPO_ROOT, "logs")
if os.path.isdir(_STANDALONE_LOGS):
    OUTROOT = _STANDALONE_LOGS
else:
    REPO = os.path.abspath(os.path.join(_SCRIPTS_DIR, "..", "..", "..", ".."))
    OUTROOT = os.path.join(REPO, "train", "lines", "9b-oxcoder", "out")

T95 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571,
       6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228}


def mean(xs):
    return sum(xs) / len(xs)


def sd(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def ci95(xs):
    if len(xs) < 2:
        return (xs[0], xs[0]) if xs else (0.0, 0.0)
    h = T95.get(len(xs) - 1, 1.96) * sd(xs) / math.sqrt(len(xs))
    m = mean(xs)
    return (m - h, m + h)


def load_summary(seed):
    p = os.path.join(OUTROOT, "dsda-seed%s" % seed, "_backtest", "summary.tsv")
    if not os.path.isfile(p):
        p = os.path.join(OUTROOT, "dsda-seed%s" % seed, "summary.tsv")
    if not os.path.isfile(p):
        return None
    rows = []
    with io.open(p, "r", encoding="utf-8") as f:
        next(f, None)  # header
        for line in f:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 5:
                continue
            rows.append({"tag": parts[0], "acc": float(parts[1]),
                         "l3": parts[2], "m20": float(parts[3]),
                         "fake": int(parts[4])})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", nargs="+", required=True)
    ap.add_argument("--pick", default="ckpt-200",
                    help="ckpt-200 / ckpt-400 / final / best（取每种子最高）")
    ap.add_argument("--ref-acc", type=float, default=73.00)
    ap.add_argument("--ref-sd", type=float, default=8.37, dest="ref_sd")
    ap.add_argument("--logs-dir", default=None, help="覆写 logs 根目录")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    if args.logs_dir:
        global OUTROOT
        OUTROOT = args.logs_dir

    picks, missing = [], []
    print("=" * 74)
    print("五种子聚合  pick=%s" % args.pick)
    print("=" * 74)
    print("%-8s %-12s %7s %8s %8s" % ("seed", "checkpoint", "acc%", "L3", "M20"))

    for s in args.seeds:
        rows = load_summary(s)
        if rows is None:
            missing.append(s)
            print("%-8s %-12s   <无 summary.tsv>" % (s, "-"))
            continue
        if args.pick == "best":
            r = max(rows, key=lambda x: x["acc"])
        else:
            cand = [x for x in rows if x["tag"] == args.pick]
            if not cand:
                missing.append(s)
                print("%-8s %-12s   <无该 checkpoint>" % (s, args.pick))
                continue
            r = cand[0]
        picks.append({"seed": s, **r})
        print("%-8s %-12s %7.2f %8s %8.4f" % (s, r["tag"], r["acc"], r["l3"], r["m20"]))

    if len(picks) < 2:
        print("\n有效种子不足 2 个，无法计算 SD。缺失：%s" % missing)
        return 1

    accs = [p["acc"] for p in picks]
    m, s_ = mean(accs), sd(accs)
    lo, hi = ci95(accs)
    print("-" * 74)
    print("均值 ± SD (n=%d) = %.2f ± %.2f" % (len(accs), m, s_))
    print("95%% CI           = [%.2f, %.2f]" % (lo, hi))
    print("范围             = [%.1f, %.1f]" % (min(accs), max(accs)))
    print()
    print("论文             = %.1f ± %.1f  (CI [80.8, 84.2])" % (args.ref_acc, args.ref_sd))
    print("偏差             = %+.2f pt" % (m - args.ref_acc))
    print()
    ratio = (s_ / args.ref_sd) if args.ref_sd else 0
    print("SD 比（本机/论文）= %.2fx" % ratio)
    if ratio > 2:
        print("判定：本机 SD 显著大于论文声明，±%.1f 的精度不可信。" % args.ref_sd)
    elif ratio < 0.5:
        print("判定：本机 SD 小于论文，精度声明成立。")
    else:
        print("判定：SD 同量级，需更多种子确认。")
    if missing:
        print("\n缺失种子：%s（这些种子需先跑 z_dsda_backtest.sh）" % missing)

    res = {"pick": args.pick, "n": len(accs), "mean": round(m, 3),
           "sd": round(s_, 3), "ci95": [round(lo, 3), round(hi, 3)],
           "range": [min(accs), max(accs)], "picks": picks, "missing": missing,
           "ref": {"mean": args.ref_acc, "sd": args.ref_sd},
           "sd_ratio": round(ratio, 2)}
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
        print("→ %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
