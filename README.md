# DSDA Paper Artifacts & Reproduction Evidence

Official artifact & empirical evidence repository for the paper:

> **Beyond Surface Adaptation: Decoupled System-Domain Adaptation and Causal Gating for Autonomous Binary Reverse Engineering and Security Agents**  
> Hanqin Yang, Ping Shang (Hangzhou Dianzi University)

---

## 1. Evaluation Provenance & Reproducibility Boundary

To ensure complete transparency, empirical assets are partitioned into two explicit cohorts:

| Cohort | Hardware & Environment | Covered Results | Included Artifacts |
|---|---|---|---|
| **Cohort A** (Full Local 5-Seed Reproduction) | Single 12 GB consumer GPU, `OxCoder-9B`, 22,243 $K=4$ samples, audited `eval_re_generalize.py` (`T=0`, binary 0/1 scoring) | **Table 2**, **Table 5**, **Table 3 (9B col)**, **Table 7 (Low-Level System row)** | Full per-seed `eval.json`, `m20.json`, `train-log.jsonl`, `summary.tsv` (`seeds 7, 11, 42, 128, 256`), `compute_repro_stats.py`, `verify_cohort_a_from_logs.py`, `multiseed-k10-and-m20strip.json` |
| **Cohort B** (Archived Cloud A800 & External Benchmarks, Single-Run Telemetry) | Decommissioned cloud A800 (80 GB), `Qwen3.8-27B`, & earlier integrated pipeline | **Table 3 (27B col)**, **Table 4**, **Table 6 ($N=120$)**, **Table 7 (HumanEval / SWE-bench / BeaverTails)** | `reproduce_eval.py`, `build_causal_gate_dataset.py`, `re_clusters.py`, `augment_user_queries.py`, `eval_cases_re.py` |

---

## 2. Three-Tier Local Reproducibility Matrix

| Tier | What Can Be Reproduced Locally | Hardware / Prerequisites | Exact Commands |
|---|---|---|---|
| **Tier 1: Zero-GPU Log, Data-Pipeline & Statistical Verification (100% Standalone)** | Recomputes all Cohort A 5-seed stats (`86.50 ± 5.76%` vs `73.00 ± 8.37%`, $t=5.823, 7.303$, Hedges' $g=1.698, 2.308$, loss `0.9386 ± 0.0341`), Tables 1–7 assertions, **AND executes all 6 data collection/sanitization stages end-to-end** (`build_dataset.py` -> `clean_kitty_toolnames.py` -> `augment_user_queries.py` -> `rebuild_2a_data.py` -> `build_z_datasets.py` -> `build_causal_gate_dataset.py`) | Python $\ge 3.10$ stdlib only (0 GPU, 0 external files) | `python scripts/verify_data_pipeline.py`<br>`python scripts/verify_cohort_a_from_logs.py`<br>`python scripts/reproduce_eval.py`<br>`python scripts/z_multiseed_stats.py --seeds 7 11 42 128 256 --pick ckpt-200` |
| **Tier 2: Single-GPU Inference & $\mathcal{M}_{20}^{\text{strip}}$ Re-evaluation** | Re-runs greedy $T=0$ inference on the 40-case benchmark (`data/eval_cases_re.py` + `data/tools.json`) and recomputes $\mathcal{M}_{20}^{\text{raw}}$ / $\mathcal{M}_{20}^{\text{strip}}$ | Single 12 GB GPU, `pip install -r requirements.txt`, base model `OrionLLM/OxCoder-9B` + LoRA adapter | `python scripts/eval_re_generalize.py --base <OxCoder-9B> --adapter <ckpt-200> --cand 10 --schema brief --dump-full --out eval.json`<br>`python scripts/z_m20_eval.py --gen eval.json.gen.jsonl --train <train.jsonl> --tokenizer <OxCoder-9B> --strip-boilerplate` |
| **Tier 3: From-Scratch 9B QLoRA Training & Cohort B Scope** | Re-trains 5-seed 9B QLoRA adapters (`r=64, alpha=128`); Cohort B (27B A800 & historical merging/safety logs) is archived by provenance boundary | Single 12 GB GPU (~3.3 h/seed) + user-supplied 22,243-sample JSONL corpus (de-weaponized corpus omitted here) | `python scripts/train_qlora9b.py --base <OxCoder-9B> --data <train.jsonl> --stage re --lora-r 64 --lora-alpha 128 --lora-dropout 0.10 --weight-decay 0.01 --epochs 1 --lr 1e-4 --ga 16 --ctx 2048 --seed 7` |

---

## 3. Paper §5.5 Architectural Module-to-Script Mapping

| Paper §5.5 Module | Script File | Purpose |
|---|---|---|
| Contract-Grounded Dataset Builder | `scripts/build_dataset.py` | Extracts grounded tool-calling traces from `data/tools.json`, `data/ops.json`, and `data/transitions.json` |
| Tool-Identifier Canonicalizer (Out-of-Catalog Gate) | `scripts/clean_kitty_toolnames.py` | Drops any completion referencing out-of-catalog tool identifiers (`0` residual violations) |
| 4-Axis Query Perturbation Generator & Hard-Negative Clustering | `scripts/augment_user_queries.py`, `scripts/re_clusters.py` | Generates $K=4$ paraphrased user prompts (`22,243` samples) and 11-cluster $k=10$ hard-negative candidate sets |
| Stage-2 Trajectory Sanitizer & Code-Fence Preservation | `scripts/rebuild_2a_data.py` | Strips injected role tokens (`0%` residual) and enforces closed code-fence boundary-aware trimming |
| Multi-Stage Split Builder (Zero-Tool Isolation Gate) | `scripts/build_z_datasets.py` | Enforces `<tool_call> == 0` across the pure coding track (`2,263` samples) |
| Counterfactual Iso-Length Gate Builder | `scripts/build_causal_gate_dataset.py` | Builds $2\times 2$ counterfactual pairs + benign controls (`22,197` samples) within $|\Delta L| \le 15$ tokens |
| Anti-Leakage Evaluation Guard & $\mathcal{M}_{20}^{\text{strip}}$ Auditor | `data/eval_cases_re.py`, `scripts/eval_re_generalize.py`, `scripts/z_m20_eval.py` | Enforces zero prompt/tool-name overlap on import and computes $\mathcal{M}_{20}^{\text{raw}}$ / $\mathcal{M}_{20}^{\text{strip}}$ |
| Zero-GPU End-to-End Pipeline Verifier | `scripts/verify_data_pipeline.py` | Runs all 6 data construction & gating stages end-to-end on synthetic/sanitized fixtures |

---

## 4. Key Verified Cohort A Results (`OxCoder-9B`, `ckpt-200`, 5 Seeds)

- **DSDA Topological Clustering (`k=10, brief, E2`)**: Tool Acc = **`86.50 ± 5.76%`** (95% CI `[79.35, 93.65]`), L3 Abstract Gen = **`14.2 ± 1.1 / 16` (`88.75 ± 6.85%`)**, Hallucinations = **`0`**, $\mathcal{M}_{20}^{\text{raw}} = 0.6079 \pm 0.0495 \to \mathcal{M}_{20}^{\text{strip}} = 0.3435 \pm 0.0570$
- **DSDA Full Schema (`k=64, full`)**: Tool Acc = **`73.00 ± 8.37%`** (95% CI `[62.61, 83.39]`), L3 Abstract Gen = **`10.2 ± 1.9 / 16` (`63.75%`)**, Hallucinations = **`0`**
- **Seed-Level Paired Two-Tailed $t$-test (`k=10` vs `k=64`, $n=5, df=4$)**: Tool Acc $t=5.823, p=0.0043 < 0.01$ (Hedges' $g=1.698$); L3 Gen $t=7.303, p=0.0019 < 0.01$ (Hedges' $g=2.308$)
- **5-Seed `ckpt-200` Training Loss**: `0.94 ± 0.03` (`0.9386 ± 0.0341`; `< 0.72` reached at steps `235–245`)
- **Long-Training Check (`seed 11`, 1,391 steps, `k=64 full`)**: `70.0%` (`-2.5 pt` vs `ckpt-200` `72.5%`), $\mathcal{M}_{20}^{\text{raw}} = 0.4027$, $\mathcal{M}_{20}^{\text{strip}} = 0.3095$

---

## 5. Repository Layout

- `repro-20261201/`: Aggregated 5-seed JSON summaries (`multiseed-k10-and-m20strip.json`, `multiseed-stats.json`), audit report (`REPRO-REPORT-20261201.md`), and Google Deep Research novelty survey (`deep_research_novelty_survey.md`)
- `logs/`: Raw per-seed `eval.json`, `m20.json`, `summary.tsv`, and `train-log.jsonl` for seeds `7, 11, 42, 128, 256` (no model weights/checkpoints)
- `scripts/`: Standalone evaluation, $\mathcal{M}_{20}^{\text{strip}}$ computation, clustering, query augmentation, QLoRA training, and deterministic verification scripts
- `data/`: De-weaponized `eval_cases_re.py` benchmark suite and sanitized contracts (`tools.json`, `ops.json`, `transitions.json`)
- `paper/`: LaTeX source (`main.tex`, `references.bib`), EN/ZH Markdown manuscripts, and publication figures (`images/*.png`)

---

## 6. SHA-256 Checksums (Evidence, Data & Script Files)

- `7a996ec27e0494a84e1ee65cf9f524f56cc95ea0ddbd2151a08bac1108df6f51`  `data/ops.json`
- `16f5e14dde0c0a45bd4214d21afaad54e770dd77142693045898a96eea0e5b84`  `data/tools.json`
- `3a23743e56ae0db8a2fcc57365aa24dd1b9a8b9bf64d9e1879582820d04d2425`  `data/transitions.json`
- `181c7eb8f8f2b18ee27d1a11beae934288fd994031a5d577dcfd82a12a807ae4`  `logs/dsda-seed11/final_k64/eval.json`
- `9e60fce0cb133446be7a03db522653b0dc342f248dcf8243b154ed621ea9eea6`  `logs/dsda-seed11/k10/eval.json`
- `331664473a44dbb233a2a5840f9e93ec3132e586328816a9c3e3ec7276f6a0e0`  `logs/dsda-seed11/k64/eval.json`
- `ff42a282e47cf0634a9593a3fb922b2fa2584ff42433816b3adcd0e91848177a`  `logs/dsda-seed128/k10/eval.json`
- `1dc4a1ed0d7604588bf1f38fe987f595a96428c6daf55b5c544ea1b6c5a05e0c`  `logs/dsda-seed128/k64/eval.json`
- `b3527155ced57d23e6eb57d8afdf14766c06ba8c9eaf38c9c47495a257fa1ecf`  `logs/dsda-seed256/k10/eval.json`
- `1df8733f5fa30b36a973c78b3fffdec7a52c5bfc94a2d5e0210474ebc246719a`  `logs/dsda-seed256/k64/eval.json`
- `395485c93ecb8c4b04b5e2c48acac532ea20e8cc5a2e398f267655aae7cbcb5d`  `logs/dsda-seed42/k10/eval.json`
- `a18cb19ec9b58217d8cf996a50f8784c2da5c772dc1b1bba4bf463be0f4acbe7`  `logs/dsda-seed42/k64/eval.json`
- `5b795e4dfa64d93f5f444161118de5e596d66470c3103f4159bfda756fdc7c09`  `logs/dsda-seed7/k0/eval.json`
- `876319100461fa4e358cf1a253c54b615eaf1b2d2acc4a9bed1f252c969525cc`  `logs/dsda-seed7/k10/eval.json`
- `b1ca35bde0ac4105b350b623c9edefb58c01e494578b771c299481f08b74a5a0`  `logs/dsda-seed7/k48/eval.json`
- `97d4e6b2f3d7f2a918f69d734e62f34cebe15d2c114b57b21984e52c41bdbd10`  `logs/dsda-seed7/k64/eval.json`
- `2003f7d37794f9e5c3096cabfb2b86e00b01e44649221f974d1e38ed93ce5ca8`  `repro-20261201/deep_research_novelty_survey.md`
- `32563b1f763ac9468a4cb9506e9c5f8ffab8f1b9faf891edda70fb21fceb289d`  `repro-20261201/multiseed-k10-and-m20strip.json`
- `e74ce2fd1710d53102cdde4ca339b780cb25563041c5d5878fe3447228615104`  `repro-20261201/multiseed-stats.json`
- `373abe78b86cee1463716b73a846543dd5d86b91251884aa2d5a3c3b8b05d7ce`  `repro-20261201/REPRO-REPORT-20261201.md`
- `e8487394ad87a04db58861c1b80b882bd56ed01cf93910682042e16e935b5af5`  `scripts/augment_user_queries.py`
- `8a22b1aa6a7ac84f66ab49baceafc4f5c1ab3621b22fb123ddf65f3f6debad04`  `scripts/build_causal_gate_dataset.py`
- `edf6b987b725ed6ca3673442f0384e545995eb14dc967f30aa95754c24327f65`  `scripts/build_dataset.py`
- `f99cd0d0a8ffa2531b285dc0edc56cf3818e2159205415577e28ecec7d7847f2`  `scripts/build_z_datasets.py`
- `b73a63a6acf0484fb4d7c9a3b3f0ee4e88635dd2eb6a1e5da7d47ced2053217a`  `scripts/clean_kitty_toolnames.py`
- `585a9433d113bf6b4a757b33aa8baef6ce84e8e4458f66acc1a7b20a3115e4f1`  `scripts/compute_repro_stats.py`
- `908d551d5d7141938cc90ffdfe517c8b9afa69b1b4f76813b344c531d94f36d9`  `scripts/eval_re_generalize.py`
- `5b61c66a59107daa795b858476595d9be210fb6d9a902b57c81243e3689337ac`  `scripts/gpu_guard.py`
- `543cc08f75dfb7a6dd116c9d259851e45b9c029bdbf36a727dee50b4d2982f73`  `scripts/re_clusters.py`
- `64cdbd6565efe8b83fb956ae89979b2d08784051a417c3ba0a3ece4739263c42`  `scripts/rebuild_2a_data.py`
- `a538b0b66d093b800c6fe4ffdb87f0fc41fb2cf0f73d9e6e59612c531f07bd94`  `scripts/reproduce_eval.py`
- `fb5c937fd8af9182b40d2769c52a2763dc42c9557e84d3640fe1efae0a753045`  `scripts/toolname.py`
- `663f33851442f8aa3023997ef8d8329ec048938f14f9a0311aa2d324144924fc`  `scripts/train_qlora9b.py`
- `dc11e0cf71eca1d5258d6e2ad68bdcb13be7cda39828da2d2500c141bc199e54`  `scripts/verify_cohort_a_from_logs.py`
- `08dec71927a40382c3f7811e4023905c56fabbc42af24560747ed1028c47f24d`  `scripts/verify_data_pipeline.py`
- `dc4cd6685f7d537087b86db461dc642fb831d656b86fc9fe2c5e53748fa2fe4f`  `scripts/z_m20_eval.py`
- `d2dd3485dab19082b2f920e130e8073ff7d4dc0d24a7e85b8c9db8d51ec6c55b`  `scripts/z_multiseed_stats.py`
