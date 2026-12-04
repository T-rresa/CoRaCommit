# P2 retrieval ablation (495 queries, CoRaCMG metrics)

| Setting | n | BLEU (GLEU) | ROUGE-L | METEOR | CIDEr |
|---|---:|---:|---:|---:|---:|
| P2-off (no retrieval) | 495 | 6.09 | 19.19 | 20.37 | 5.154 |
| P2-on (top-5) | 495 | 8.74 | 23.24 | 20.99 | 8.626 |
| Delta (on - off) | 495 | +2.65 | +4.05 | +0.62 | +3.471 |

BLEU is corpus-level GLEU (CoRaCMG tokenizer); ROUGE-L is the corpus-level
rouge_score BootstrapAggregator F-measure; METEOR is the per-sentence NLTK mean;
CIDEr uses CoRaCMG's custom tokenizer and CiderScorer on the eval.py scale (x10).
