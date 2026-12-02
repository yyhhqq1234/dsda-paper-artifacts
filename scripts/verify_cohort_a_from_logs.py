#!/usr/bin/env python3
"""Zero-GPU deterministic verifier for Cohort A (5-seed OxCoder-9B reproduction).

Reads only local log/summary JSON artifacts inside dsda-paper-artifacts/ and
recomputes all Cohort A statistics (means, sample SDs, 95% t-CIs, paired t-tests,
step-200 training losses, seed-7 ablation sweep, seed-11 long-training check,
and M20 raw/strip cross-checks) using pure Python stdlib.
"""
from __future__ import annotations

import json
import math
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(ROOT, "logs")
REPRO_JSON = os.path.join(ROOT, "repro-20261201", "multiseed-k10-and-m20strip.json")
SEEDS = ["7", "11", "42", "128", "256"]
T95_DF4 = 2.7764451051977987


def mean(xs: list[float]) -> float:
    return sum(xs) / len(xs)


def sd(xs: list[float]) -> float:
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def ci95(xs: list[float]) -> tuple[float, float]:
    m = mean(xs)
    h = T95_DF4 * sd(xs) / math.sqrt(len(xs))
    return (round(m - h, 3), round(m + h, 3))


def paired_t_df4(a: list[float], b: list[float]) -> float:
    diffs = [x - y for x, y in zip(a, b)]
    return mean(diffs) / (sd(diffs) / math.sqrt(len(diffs)))


def pearson_r(xs: list[float], ys: list[float]) -> float:
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy)


def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def main() -> int:
    k10_acc, k10_l3, k10_fab = [], [], []
    k64_acc, k64_l3, k64_fab = [], [], []
    step200_losses = []
    steps_below_072 = []

    for s in SEEDS:
        e10 = load_json(os.path.join(LOGS, f"dsda-seed{s}", "k10", "eval.json"))
        e64 = load_json(os.path.join(LOGS, f"dsda-seed{s}", "k64", "eval.json"))
        k10_acc.append(e10["acc"] * 100.0)
        k10_l3.append(float(e10["by_level"]["L3"]["hit"]))
        k10_fab.append(int(e10["fake"]))
        k64_acc.append(e64["acc"] * 100.0)
        k64_l3.append(float(e64["by_level"]["L3"]["hit"]))
        k64_fab.append(int(e64["fake"]))

        lp = os.path.join(LOGS, f"dsda-seed{s}", "train-log.jsonl")
        rows = [json.loads(line) for line in open(lp, "r", encoding="utf-8") if line.strip()]
        r200 = next(r for r in rows if r.get("step") == 200)
        step200_losses.append(float(r200["loss"]))
        below = [r["step"] for r in rows if "loss" in r and r["loss"] < 0.72]
        if below:
            steps_below_072.append(below[0])

    # 1. Verify 5-seed k=10 & k=64 stats
    assert round(mean(k10_acc), 2) == 86.50, k10_acc
    assert round(sd(k10_acc), 2) == 5.76, k10_acc
    assert ci95(k10_acc) == (79.354, 93.646)
    assert round(mean(k10_l3), 2) == 14.20 and round(sd(k10_l3), 2) == 1.10
    assert sum(k10_fab) == 0

    assert round(mean(k64_acc), 2) == 73.00, k64_acc
    assert round(sd(k64_acc), 2) == 8.37, k64_acc
    assert ci95(k64_acc) == (62.611, 83.389)
    assert round(mean(k64_l3), 2) == 10.20 and round(sd(k64_l3), 2) == 1.92
    assert sum(k64_fab) == 0

    t_acc = paired_t_df4(k10_acc, k64_acc)
    t_l3 = paired_t_df4(k10_l3, k64_l3)
    assert abs(t_acc - 5.823) < 0.01, t_acc
    assert abs(t_l3 - 7.303) < 0.01, t_l3

    # 2. Verify step-200 training loss
    assert abs(mean(step200_losses) - 0.9386) < 0.0002, step200_losses
    assert abs(sd(step200_losses) - 0.0341) < 0.0002, step200_losses
    assert all(235 <= st <= 245 for st in steps_below_072), steps_below_072

    # 3. Verify seed 7 ablation sweep
    s7_k0 = load_json(os.path.join(LOGS, "dsda-seed7", "k0", "eval.json"))
    s7_k10 = load_json(os.path.join(LOGS, "dsda-seed7", "k10", "eval.json"))
    s7_k48 = load_json(os.path.join(LOGS, "dsda-seed7", "k48", "eval.json"))
    s7_k64 = load_json(os.path.join(LOGS, "dsda-seed7", "k64", "eval.json"))
    assert round(s7_k0["acc"] * 100, 1) == 52.5 and s7_k0["fake"] == 4
    assert round(s7_k10["acc"] * 100, 1) == 95.0 and s7_k10["by_level"]["L3"]["hit"] == 16
    assert round(s7_k48["acc"] * 100, 1) == 80.0 and s7_k48["fake"] == 0
    assert round(s7_k64["acc"] * 100, 1) == 82.5 and s7_k64["fake"] == 0

    # 4. Verify seed 11 long-training check
    s11_final = load_json(os.path.join(LOGS, "dsda-seed11", "final_k64", "eval.json"))
    assert round(s11_final["acc"] * 100, 1) == 70.0 and s11_final["fake"] == 0

    # 5. Cross-check M20 raw/strip summary JSON
    repro = load_json(REPRO_JSON)
    assert round(repro["k10_brief"]["summary"]["m20_raw_mean"], 4) == 0.6079
    assert round(repro["k10_brief"]["summary"]["m20_strip_mean"], 4) == 0.3435
    assert round(repro["k64_full"]["summary"]["m20_raw_mean"], 4) == 0.5616
    assert round(repro["k64_full"]["summary"]["m20_strip_mean"], 4) == 0.3447

    r10_raw = pearson_r([r["m20_raw"] for r in repro["k10_brief"]["per_seed"]], k10_acc)
    r10_strip = pearson_r([r["m20_strip"] for r in repro["k10_brief"]["per_seed"]], k10_acc)
    assert abs(r10_raw - 0.8064) < 0.002 and abs(r10_strip - 0.4966) < 0.002

    print("[OK] Cohort A zero-GPU verification passed:")
    print(f"  - k=10 (brief, 5 seeds): Acc = {mean(k10_acc):.2f} +/- {sd(k10_acc):.2f}% | CI95 = {ci95(k10_acc)} | L3 = {mean(k10_l3):.2f}/16 | fab = 0")
    print(f"  - k=64 (full,  5 seeds): Acc = {mean(k64_acc):.2f} +/- {sd(k64_acc):.2f}% | CI95 = {ci95(k64_acc)} | L3 = {mean(k64_l3):.2f}/16 | fab = 0")
    print(f"  - Paired t-test (df=4):  t_acc = {t_acc:.3f}, t_L3 = {t_l3:.3f}")
    print(f"  - step-200 train loss:   {mean(step200_losses):.4f} +/- {sd(step200_losses):.4f} (<0.72 at steps {steps_below_072})")
    print(f"  - seed 7 ablation:       k0=52.5% (4 fab), k10=95.0%, k48=80.0%, k64=82.5%")
    print(f"  - seed 11 final (k=64):  70.0% (-2.5 pt vs ckpt-200 72.5%)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
