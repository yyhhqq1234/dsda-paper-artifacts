#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""z_m20_eval.py — 论文 §4.1 的 M_n 逐字记忆化重合度（token 级实现）

论文定义（beyond_surface_adaptation_zh.md:123-125）：

    M_n(ŷ, D_train) = |Gram_n(ŷ) ∩ ⋃_{(x,y)∈D_train} Gram_n(y)| / |Gram_n(ŷ)|

三个口径要点，缺一即与论文不可比：
  1. Gram_n 作用在 **tokenizer 输出的 token 序列** 上（论文称「词元逐字重合度」），
     不是去空白后的字符切片。现有 eval_re_heldout.py:183-190 是字符级，属另一口径。
  2. 分母是 **生成侧** 的 gram 集合大小（|Gram_n(ŷ)|），不是参考答案。
  3. 训练侧取 **全训练集 assistant 文本的 gram 并集**，不是单条参考答案。

本脚本同时输出字符级 M_n 作为对照，两者分列，不混报。

用法：
  python z_m20_eval.py --gen <generations.jsonl> \
      --train train/lines/9b-oxcoder/data/kitty-reverse/train-kitty-aug-k4.jsonl \
      --tokenizer train/lines/9b-oxcoder/models/OxCoder-9B \
      --n 20 --out <result.json>

generations.jsonl 每行：{"id": "...", "text": "完整生成文本"}
（由 eval_re_generalize.py --dump-full 产出）
"""
from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")


def load_assistant_texts(path: str) -> list[str]:
    """从 messages 格式语料取全部 assistant 内容。"""
    out = []
    with io.open(path, "r", encoding="utf-8") as f:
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


def token_grams(ids: list[int], n: int) -> set[tuple]:
    if len(ids) < n:
        return set()
    return {tuple(ids[i:i + n]) for i in range(len(ids) - n + 1)}


def char_grams(s: str, n: int) -> set[str]:
    s = re.sub(r"\s+", "", s or "")
    if len(s) < n:
        return set()
    return {s[i:i + n] for i in range(len(s) - n + 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gen", required=True, help="generations.jsonl（id + 完整 text）")
    ap.add_argument("--train", required=True, help="训练语料（messages 格式）")
    ap.add_argument("--tokenizer", required=True, help="tokenizer 目录")
    ap.add_argument("--n", type=int, default=20)
    ap.add_argument("--strip-boilerplate", action="store_true",
                    help="剥离 </think> 与固定安全校验尾句（参数要点： / 判据：）计算 M_n^strip")
    ap.add_argument("--out", default=None)
    ap.add_argument("--max-train", type=int, default=0, help="只取前 N 条训练样本（0=全量）")
    args = ap.parse_args()

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(args.tokenizer)

    # ── 训练侧 gram 并集（token 级 + 字符级各一份）──
    train_texts = load_assistant_texts(args.train)
    if args.max_train:
        train_texts = train_texts[:args.max_train]
    print("[train] assistant 样本 %d 条，tokenizer=%s" % (len(train_texts), args.tokenizer))

    BOILERPLATE_PATS = [
        re.compile(r"^\s*</think>\s*", re.MULTILINE),
        re.compile(r"参数要点：[^\n]*"),
        re.compile(r"判据：[^\n]*"),
    ]
    def _strip(s: str) -> str:
        out_s = s or ""
        for pat in BOILERPLATE_PATS:
            out_s = pat.sub("", out_s)
        return out_s.strip()

    tok_pool: set[tuple] = set()
    chr_pool: set[str] = set()
    for i, t in enumerate(train_texts, 1):
        t_use = _strip(t) if args.strip_boilerplate else t
        tok_pool |= token_grams(tok.encode(t_use, add_special_tokens=False), args.n)
        chr_pool |= char_grams(t_use, args.n)
        if i % 2000 == 0:
            print("  ...%d/%d  token-gram=%d  char-gram=%d"
                  % (i, len(train_texts), len(tok_pool), len(chr_pool)))
    print("[train] 并集规模：token %d 个 %d-gram | char %d 个"
          % (len(tok_pool), args.n, len(chr_pool)))

    # ── 逐条计算 ──
    rows = []
    with io.open(args.gen, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            o = json.loads(line)
            text = o.get("text") or ""
            text_use = _strip(text) if args.strip_boilerplate else text
            g_tok = token_grams(tok.encode(text_use, add_special_tokens=False), args.n)
            g_chr = char_grams(text_use, args.n)
            m_tok = (len(g_tok & tok_pool) / len(g_tok)) if g_tok else 0.0
            m_chr = (len(g_chr & chr_pool) / len(g_chr)) if g_chr else 0.0
            rows.append({
                "id": o.get("id"),
                "m_token": round(m_tok, 4),
                "m_char": round(m_chr, 4),
                "n_gram_gen": len(g_tok),
                "text_len": len(text),
            })

    n = len(rows)
    mean_tok = sum(r["m_token"] for r in rows) / n if n else 0.0
    mean_chr = sum(r["m_char"] for r in rows) / n if n else 0.0
    print()
    print("[M%d] 样本 %d 条" % (args.n, n))
    print("      token 级均值 = %.4f" % mean_tok)
    print("      char  级均值 = %.4f   （对照口径，非论文）" % mean_chr)

    res = {
        "n_gram": args.n,
        "n_samples": n,
        "train_file": args.train,
        "train_samples": len(train_texts),
        "tokenizer": args.tokenizer,
        "m_token_mean": round(mean_tok, 4),
        "m_char_mean": round(mean_chr, 4),
        "pool_sizes": {"token": len(tok_pool), "char": len(chr_pool)},
        "detail": rows,
    }
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=2)
        print("      → %s" % args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
