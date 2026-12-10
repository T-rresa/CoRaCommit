# Reproducing the experiments

This document reproduces the evaluation reported in the paper: the
495-query leakage-controlled comparison (Table 3) and its no-retrieval
ablation, both scored with the CoRaCMG metric protocol.

## Environment

```bash
conda env create -f fusion_search/environment.yml
conda activate coracommit_env
pip install -r experiment/requirements.txt
python -m nltk.downloader punkt punkt_tab wordnet omw-1.4
```

CIDEr uses CoRaCMG's metric code. Clone the repository and pin the commit used
for the reported results:

```bash
git clone https://github.com/riverBag/CoRaCMG /path/to/CoRaCMG
git -C /path/to/CoRaCMG checkout b47d9792662944c822dabe869acc2b8a47749210
export CORACMG_METRIC_DIR=/path/to/CoRaCMG/scripts/metric
```

PowerShell:

```powershell
git clone https://github.com/riverBag/CoRaCMG C:\path\to\CoRaCMG
git -C C:\path\to\CoRaCMG checkout b47d9792662944c822dabe869acc2b8a47749210
$env:CORACMG_METRIC_DIR = "C:\path\to\CoRaCMG\scripts\metric"
```

Generation calls SiliconFlow's OpenAI-compatible endpoint; put the key in
`experiment/configs/.env.siliconflow`:

```bash
SILICONFLOW_API_KEY=...
```

Scoring alone does not need an API key: the generated outputs are tracked.

## Inputs

All inputs needed for scoring are tracked under `experiment/results/p2_495/`:

| Input | Path |
|---|---|
| 495-query test set | `experiment/results/p2_495/leakage_test_495.jsonl` |
| Strict P2 top-5 exemplars (gzip) | `experiment/results/p2_495/top5_p2_strict_495.jsonl.gz` |
| Repository-disjoint split | `experiment/results/p2_495/split_repo_disjoint_22.json` |
| Plugin outputs (aligned, re-scored on the 495 ids) | `experiment/results/p2_495/merged_aligned_945_scored_hf.jsonl` |
| CoRaCommit outputs (paper condition) | `experiment/results/p2_495/p2_tool_495_5ex.jsonl` |
| CoRaCommit outputs (no retrieval) | `experiment/results/p2_495/p2_tool_495_noretrieval.jsonl` |

The scoring commands below read these paths directly. The generation commands
use `experiment/outputs/`; run `scripts/prepare_repro.sh` (or
`scripts/prepare_repro.ps1` on Windows) once to materialize those files from
the tracked copies.

## Test set and retrieval

The tracked 495-query test set and top-5 exemplars are the ones used in the
paper, so scoring can be reproduced without rebuilding them. To rebuild them,
place the full ApacheCM-derived corpus under `resource/` (see the dataset link
in the top-level README) and run:

```bash
python experiment/scripts/build_leakage_split.py
python experiment/scripts/retrieve_p2_top5.py
```

`build_leakage_split.py` holds out 22 repositories (seed 42), builds the
retrieval pool from the remaining 28 repositories, and applies temporal,
issue, and exact-hash filters. This yields 497 candidate queries; removing the
two early-2014 P2a fallback queries leaves the 495-query test set.

## Generation

```bash
./scripts/prepare_repro.sh

# with top-5 exemplars (paper condition)
python experiment/scripts/run_p2_tool_generation.py --no-exemplar-cap \
  --test experiment/outputs/leakage/leakage_test_495.jsonl \
  --top5 experiment/outputs/leakage/top5_p2_strict_495.jsonl \
  --output experiment/outputs/leakage/p2_tool_495_5ex.jsonl

# without retrieval (ablation condition)
python experiment/scripts/run_p2_tool_generation.py --no-retrieval \
  --test experiment/outputs/leakage/leakage_test_495.jsonl \
  --top5 experiment/outputs/leakage/top5_p2_strict_495.jsonl \
  --output experiment/outputs/leakage/p2_tool_495_noretrieval.jsonl
```

Both conditions use the same model (`deepseek-chat`, i.e., DeepSeek-V3.2),
temperature 0, and at most 1,024 output tokens; only the exemplars differ.

## Scoring (CoRaCMG protocol)

```bash
python experiment/scripts/score_p2_test_plugins_coracmg.py \
  --scored experiment/results/p2_495/merged_aligned_945_scored_hf.jsonl \
  --test experiment/results/p2_495/leakage_test_495.jsonl \
  --p2-tool-5ex experiment/results/p2_495/p2_tool_495_5ex.jsonl \
  --output-csv experiment/outputs/reports/p2_test495_plugin_scores_coracmg.csv \
  --output-md experiment/outputs/reports/p2_test495_plugin_scores_coracmg.md

python experiment/scripts/score_p2_ablation_coracmg.py \
  --test experiment/results/p2_495/leakage_test_495.jsonl \
  --off experiment/results/p2_495/p2_tool_495_noretrieval.jsonl \
  --on experiment/results/p2_495/p2_tool_495_5ex.jsonl \
  --output-csv experiment/outputs/reports/retrieval_ablation_coracmg.csv \
  --output-md experiment/outputs/reports/retrieval_ablation_coracmg.md
```

Metrics: BLEU is corpus-level GLEU computed with CoRaCMG's tokenizer;
ROUGE-L is the corpus-level `rouge_score` BootstrapAggregator F-measure;
METEOR is the mean of per-sentence NLTK `single_meteor_score` with
`word_tokenize`; CIDEr uses CoRaCMG's custom tokenizer and CiderScorer on the
`eval.py` scale (scorer output multiplied by 10).

Both scripts sort the query ids so the sample order is fixed.

## Expected results (Table 3)

| Setting | BLEU (GLEU) | CIDEr | METEOR | ROUGE-L |
|---|---:|---:|---:|---:|
| Auto Commit Message | 4.12 | 3.000 | 1.30 | 5.73 |
| AI Commit | 3.21 | 0.016 | 17.39 | 11.40 |
| Commit Sage | 5.18 | 0.194 | 18.98 | 14.24 |
| CoRaCommit w/o retrieval | 6.09 | 5.154 | 20.37 | 19.25 |
| CoRaCommit | 8.74 | 8.626 | 20.99 | 23.23 |

The same values are stored in
`experiment/results/p2_495/p2_test495_plugin_scores_coracmg.csv` (comparison)
and `experiment/results/p2_495/retrieval_ablation_coracmg.csv` (ablation).

Note: `rouge_score`'s BootstrapAggregator uses Monte-Carlo resampling, so
ROUGE-L can vary by up to about 0.1 across reruns; the other metrics are
deterministic. The values above are the ones reported in the paper.

## Legacy 945-sample runs

The artifact also retains the earlier 945-sample runs, which use the Table 3
metric pipeline (sacrebleu BLEU, `rouge_score` ROUGE-L, NLTK METEOR,
PTB/pycocoevalcap CIDEr). They are not the numbers reported in the paper and
are kept for reference under `experiment/results/table3/` and
`experiment/outputs/`; see `experiment/scripts/score_merged.py`,
`score_p2_comparison_table3.py`, and `score_p2_tool_table3.py`.