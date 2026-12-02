import argparse
import json
import math
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
from transformers import AutoTokenizer

_SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_SCRIPTS_DIR)

SEEDS = ["7", "11", "42", "128", "256"]
T95_4 = 2.7764451051977987

BOILERPLATE_PATTERNS = [
    re.compile(r"^\s*</think>\s*", re.MULTILINE),
    re.compile(r"参数要点：[^\n]*"),
    re.compile(r"判据：[^\n]*"),
]


def strip_boilerplate(text: str) -> str:
    s = text or ""
    for pat in BOILERPLATE_PATTERNS:
        s = pat.sub("", s)
    return s.strip()


def load_assistant_texts(path: str) -> list[str]:
    out = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            msgs = o.get("messages") or []
            a = next((m.get("content") for m in msgs if m.get("role") == "assistant"), None)
            if a:
                out.append(a)
    return out


def token_grams(ids: list[int], n: int = 20) -> set[tuple]:
    if len(ids) < n:
        return set()
    return {tuple(ids[i : i + n]) for i in range(len(ids) - n + 1)}


def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def sd(xs):
    if len(xs) < 2:
        return 0.0
    m = mean(xs)
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (len(xs) - 1))


def ci95(xs):
    if len(xs) < 2:
        return [xs[0], xs[0]] if xs else [0.0, 0.0]
    m = mean(xs)
    h = T95_4 * sd(xs) / math.sqrt(len(xs))
    return [round(m - h, 3), round(m + h, 3)]


def pearson_r(xs, ys):
    n = len(xs)
    if n < 2:
        return 0.0
    mx, my = mean(xs), mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    return num / (dx * dy) if dx > 0 and dy > 0 else 0.0


def compute_m20(gen_path: str, tok, raw_pool: set[tuple], strip_pool: set[tuple]) -> tuple[float, float]:
    raw_scores = []
    strip_scores = []
    with open(gen_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            text = o.get("text") or ""
            g_raw = token_grams(tok.encode(text, add_special_tokens=False), 20)
            raw_scores.append((len(g_raw & raw_pool) / len(g_raw)) if g_raw else 0.0)
            st = strip_boilerplate(text)
            g_strip = token_grams(tok.encode(st, add_special_tokens=False), 20)
            strip_scores.append((len(g_strip & strip_pool) / len(g_strip)) if g_strip else 0.0)
    return round(mean(raw_scores), 4), round(mean(strip_scores), 4)


def collect_regime(outroot: str, subdir_candidates: list[str], tok, raw_pool: set[tuple], strip_pool: set[tuple]):
    rows = []
    for s in SEEDS:
        d = None
        for sub in subdir_candidates:
            cand_ckpt = os.path.join(outroot, f"dsda-seed{s}", sub, "ckpt-200")
            cand_flat = os.path.join(outroot, f"dsda-seed{s}", sub)
            if os.path.isfile(os.path.join(cand_ckpt, "eval.json")):
                d = cand_ckpt
                break
            if os.path.isfile(os.path.join(cand_flat, "eval.json")):
                d = cand_flat
                break
        if d is None:
            print(f"[warn] missing seed {s} in {subdir_candidates}")
            continue
        ev_p = os.path.join(d, "eval.json")
        gen_p = os.path.join(d, "eval.json.gen.jsonl")
        if not os.path.isfile(ev_p) or not os.path.isfile(gen_p):
            print(f"[warn] missing {ev_p} or {gen_p} (gen.jsonl required for M20 recomputation)")
            continue
        ev = json.load(open(ev_p, "r", encoding="utf-8"))
        l3 = ev.get("by_level", {}).get("L3", {})
        m20_raw, m20_strip = compute_m20(gen_p, tok, raw_pool, strip_pool)
        rows.append({
            "seed": s,
            "acc_pct": round(ev["acc"] * 100, 2),
            "hit": ev.get("hit"),
            "n_tool": ev.get("n"),
            "l3_hit": l3.get("hit", 0),
            "l3_n": l3.get("n", 0),
            "l3_pct": round(100.0 * l3.get("hit", 0) / l3.get("n", 16), 2),
            "fake": ev.get("fake", 0),
            "m20_raw": m20_raw,
            "m20_strip": m20_strip,
        })
    accs = [r["acc_pct"] for r in rows]
    l3_hits = [r["l3_hit"] for r in rows]
    l3_pcts = [r["l3_pct"] for r in rows]
    m20_raws = [r["m20_raw"] for r in rows]
    m20_strips = [r["m20_strip"] for r in rows]
    return {
        "n_seeds": len(rows),
        "per_seed": rows,
        "summary": {
            "acc_mean": round(mean(accs), 2),
            "acc_sd": round(sd(accs), 2),
            "acc_ci95": ci95(accs),
            "acc_range": [min(accs), max(accs)] if accs else [],
            "l3_hit_mean": round(mean(l3_hits), 2),
            "l3_hit_sd": round(sd(l3_hits), 2),
            "l3_pct_mean": round(mean(l3_pcts), 2),
            "l3_pct_sd": round(sd(l3_pcts), 2),
            "m20_raw_mean": round(mean(m20_raws), 4),
            "m20_raw_sd": round(sd(m20_raws), 4),
            "m20_strip_mean": round(mean(m20_strips), 4),
            "m20_strip_sd": round(sd(m20_strips), 4),
            "pearson_r_m20_raw_vs_acc": round(pearson_r(m20_raws, accs), 4),
            "pearson_r_m20_strip_vs_acc": round(pearson_r(m20_strips, accs), 4),
        },
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs-root", default=os.path.join(_REPO_ROOT, "logs"))
    ap.add_argument("--base", default=os.environ.get("DSDA_BASE_MODEL", "OrionLLM/OxCoder-9B"))
    ap.add_argument("--train-data", required=True, help="Path to training JSONL (train-kitty-aug-k4.jsonl)")
    ap.add_argument("--out", default=os.path.join(_REPO_ROOT, "repro-20261201", "multiseed-k10-and-m20strip.json"))
    args = ap.parse_args()

    tok = AutoTokenizer.from_pretrained(args.base)
    train_texts = load_assistant_texts(args.train_data)
    raw_pool = set()
    strip_pool = set()
    for t in train_texts:
        raw_pool |= token_grams(tok.encode(t, add_special_tokens=False), 20)
        strip_pool |= token_grams(tok.encode(strip_boilerplate(t), add_special_tokens=False), 20)

    res_k64_full = collect_regime(args.logs_root, ["_backtest", "k64"], tok, raw_pool, strip_pool)
    res_k10_brief = collect_regime(args.logs_root, ["_backtest_k10", "k10"], tok, raw_pool, strip_pool)

    # Also collect seed 7 ablation k=0, k=48 if present
    ablation_seed7 = {}
    for label, subs in [("k0_brief", ["_backtest_k0", "k0"]), ("k10_brief", ["_backtest_k10", "k10"]), ("k48_brief", ["_backtest_k48", "k48"]), ("k64_full", ["_backtest", "k64"])]:
        p = g = None
        for sub in subs:
            for base_d in (os.path.join(args.logs_root, "dsda-seed7", sub, "ckpt-200"), os.path.join(args.logs_root, "dsda-seed7", sub)):
                if os.path.isfile(os.path.join(base_d, "eval.json")) and os.path.isfile(os.path.join(base_d, "eval.json.gen.jsonl")):
                    p = os.path.join(base_d, "eval.json")
                    g = os.path.join(base_d, "eval.json.gen.jsonl")
                    break
            if p:
                break
        if p and g:
            ev = json.load(open(p, "r", encoding="utf-8"))
            l3 = ev.get("by_level", {}).get("L3", {})
            m_raw, m_strip = compute_m20(g, tok, raw_pool, strip_pool)
            ablation_seed7[label] = {
                "acc_pct": round(ev["acc"] * 100, 2),
                "hit": ev.get("hit"),
                "l3_hit": l3.get("hit", 0),
                "fake": ev.get("fake", 0),
                "m20_raw": m_raw,
                "m20_strip": m_strip,
            }

    # Compute 5-seed step-200 training loss from train-log.jsonl
    step200_losses = {}
    for s in SEEDS:
        lp = os.path.join(args.logs_root, f"dsda-seed{s}", "train-log.jsonl")
        if os.path.isfile(lp):
            rows = [json.loads(l) for l in open(lp, "r", encoding="utf-8") if l.strip()]
            r200 = next((r for r in rows if r.get("step") == 200), None)
            if r200 is not None:
                step200_losses[s] = round(r200["loss"], 4)
    loss_vals = list(step200_losses.values())

    # Compute seed 11 final (1391 steps) k=64 full stats
    s11_final = {}
    p11 = os.path.join(args.logs_root, "dsda-seed11", "_backtest", "final", "eval.json")
    g11 = os.path.join(args.logs_root, "dsda-seed11", "_backtest", "final", "eval.json.gen.jsonl")
    if not os.path.isfile(p11):
        p11 = os.path.join(args.logs_root, "dsda-seed11", "final_k64", "eval.json")
        g11 = os.path.join(args.logs_root, "dsda-seed11", "final_k64", "eval.json.gen.jsonl")
    if os.path.isfile(p11) and os.path.isfile(g11):
        ev11 = json.load(open(p11, "r", encoding="utf-8"))
        l3_11 = ev11.get("by_level", {}).get("L3", {})
        m_raw_11, m_strip_11 = compute_m20(g11, tok, raw_pool, strip_pool)
        s11_final = {
            "acc_pct": round(ev11["acc"] * 100, 2),
            "hit": ev11.get("hit"),
            "l3_hit": l3_11.get("hit", 0),
            "l3_n": l3_11.get("n", 16),
            "l3_pct": round(100.0 * l3_11.get("hit", 0) / l3_11.get("n", 16), 2),
            "fake": ev11.get("fake", 0),
            "m20_raw": m_raw_11,
            "m20_strip": m_strip_11,
        }

    out = {
        "step200_train_loss": {
            "per_seed": step200_losses,
            "mean": round(mean(loss_vals), 4),
            "sd": round(sd(loss_vals), 4),
        },
        "k64_full": res_k64_full,
        "k10_brief": res_k10_brief,
        "seed7_ablation": ablation_seed7,
        "seed11_final_k64_full": s11_final,
    }
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
