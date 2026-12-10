# Verification: Table 3 reproduction

Date: 2026-12-06
Environment: `coracommit_env`, Python 3.10, CoRaCMG metric code at
`b47d9792662944c822dabe869acc2b8a47749210`.

Commands (from `docs/REPRODUCE.md`):

```bash
export CORACMG_METRIC_DIR=/path/to/CoRaCMG/scripts/metric

python experiment/scripts/score_p2_ablation_coracmg.py \
  --test experiment/results/p2_495/leakage_test_495.jsonl \
  --off experiment/results/p2_495/p2_tool_495_noretrieval.jsonl \
  --on experiment/results/p2_495/p2_tool_495_5ex.jsonl

python experiment/scripts/score_p2_test_plugins_coracmg.py \
  --scored experiment/results/p2_495/merged_aligned_945_scored_hf.jsonl \
  --test experiment/results/p2_495/leakage_test_495.jsonl \
  --p2-tool-5ex experiment/results/p2_495/p2_tool_495_5ex.jsonl
```

Ablation output:

| Setting | n | BLEU (GLEU) | ROUGE-L | METEOR | CIDEr |
|---|---:|---:|---:|---:|---:|
| CoRaCommit w/o retrieval | 495 | 6.09 | 19.22 | 20.37 | 5.154 |
| CoRaCommit (top-5) | 495 | 8.74 | 23.25 | 20.99 | 8.626 |

Comparison output:

| Setting | n | BLEU (GLEU) | ROUGE-L | METEOR | CIDEr |
|---|---:|---:|---:|---:|---:|
| Auto Commit Message | 495 | 4.12 | 5.74 | 1.30 | 3.000 |
| AI Commit | 495 | 3.21 | 11.39 | 17.39 | 0.016 |
| Commit Sage | 495 | 5.18 | 14.26 | 18.98 | 0.194 |
| CoRaCommit | 495 | 8.74 | 23.28 | 20.99 | 8.626 |

The BLEU, METEOR, and CIDEr values match the paper exactly. ROUGE-L differs from
the paper by 0.03--0.05, within the Monte-Carlo variance documented in
`docs/REPRODUCE.md` (up to about 0.1 across reruns).