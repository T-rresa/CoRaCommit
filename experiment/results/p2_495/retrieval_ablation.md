# P2 retrieval ablation (495 queries)

| Setting | n | BLEU | ROUGE-L | METEOR | CIDEr |
|---|---:|---:|---:|---:|---:|
| P2-off (no retrieval) | 495 | 4.54 | 19.23 | 20.36 | 0.37 |
| P2-on (top-5) | 495 | 6.21 | 23.22 | 20.98 | 0.61 |
| Delta (on - off) | 495 | +1.67 [+1.12, +2.26] | +3.99 [+2.88, +5.11] | +0.62 [-0.33, +1.59] | +0.24 [+0.17, +0.32] |

BLEU, ROUGE-L, and METEOR are reported on a 0-100 scale; CIDEr is the raw 0-10 score.
Brackets are paired bootstrap 95% confidence intervals for the mean difference.
