# P2 comparison on 495 test queries (Table 3 metrics)

| Extension | n | BLEU | CIDEr | METEOR | ROUGE-L |
|---|---:|---:|---:|---:|---:|
| Auto Commit Message | 495 | 1.81 | 0.039 | 1.30 | 5.72 |
| AI Commit | 495 | 1.77 | 0.002 | 17.38 | 11.41 |
| Commit Sage | 495 | 2.40 | 0.025 | 18.97 | 14.25 |
| CoRaCommit (P2 top-5) | 495 | 6.21 | 0.608 | 20.98 | 23.22 |
| CoRaCommit (no retrieval) | 495 | 4.54 | 0.367 | 20.36 | 19.23 |

BLEU, METEOR, and ROUGE-L are on a 0-100 scale; CIDEr is raw 0-10.
