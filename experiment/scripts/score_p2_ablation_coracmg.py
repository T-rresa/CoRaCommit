# -*- coding: utf-8 -*-
"""Score the P2 retrieval ablation (no retrieval vs top-5) under CoRaCMG metrics.

Inputs:
  - experiment/outputs/leakage/leakage_test_495.jsonl (references)
  - experiment/outputs/leakage/p2_tool_495_noretrieval.jsonl (off)
  - experiment/outputs/leakage/p2_tool_495_5ex.jsonl (on)

Outputs:
  - experiment/results/p2_495/retrieval_ablation_coracmg.csv / .md

Requires CORACMG_METRIC_DIR=<CoRaCMG>/scripts/metric (for cider_scorer).
Ids are sorted so the ROUGE BootstrapAggregator is deterministic, matching the
paper's Table 3.
"""

import argparse
import csv
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
EXPERIMENT_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(SCRIPT_DIR))

from score_p2_test_plugins_coracmg import metrics, read_jsonl  # noqa: E402


def load_success(path):
    return {
        str(r["id"]): r
        for r in read_jsonl(path)
        if r.get("status") == "success" and r.get("pred") is not None
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--test",
        default=str(EXPERIMENT_DIR / "outputs" / "leakage" / "leakage_test_495.jsonl"),
    )
    parser.add_argument(
        "--off",
        default=str(EXPERIMENT_DIR / "outputs" / "leakage" / "p2_tool_495_noretrieval.jsonl"),
    )
    parser.add_argument(
        "--on",
        default=str(EXPERIMENT_DIR / "outputs" / "leakage" / "p2_tool_495_5ex.jsonl"),
    )
    parser.add_argument(
        "--output-csv",
        default=str(EXPERIMENT_DIR / "results" / "p2_495" / "retrieval_ablation_coracmg.csv"),
    )
    parser.add_argument(
        "--output-md",
        default=str(EXPERIMENT_DIR / "results" / "p2_495" / "retrieval_ablation_coracmg.md"),
    )
    args = parser.parse_args()

    test = {str(r["id"]): r for r in read_jsonl(args.test)}
    off = load_success(args.off)
    on = load_success(args.on)
    ids = sorted(
        [i for i in test if i in off and i in on],
        key=lambda x: int(x) if x.isdigit() else x,
    )
    if not ids:
        raise SystemExit("No common successful ids between the two conditions.")

    refs = [test[i].get("message", "") for i in ids]
    off_m = metrics(refs, [off[i]["pred"] for i in ids])
    on_m = metrics(refs, [on[i]["pred"] for i in ids])
    keys = ("BLEU_GLEU", "ROUGE_L", "METEOR", "CIDEr_eval_print")
    delta = {k: on_m[k] - off_m[k] for k in keys}

    rows = [("P2-off (no retrieval)", off_m), ("P2-on (top-5)", on_m)]

    Path(args.output_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["setting", "n", "BLEU_GLEU", "ROUGE_L", "METEOR", "CIDEr_scorer", "CIDEr_eval_print"]
        )
        for name, m in rows:
            w.writerow(
                [
                    name,
                    m["n"],
                    round(m["BLEU_GLEU"], 4),
                    round(m["ROUGE_L"], 4),
                    round(m["METEOR"], 4),
                    round(m["CIDEr_scorer"], 4),
                    round(m["CIDEr_eval_print"], 4),
                ]
            )
        w.writerow(
            [
                "Delta (on - off)",
                len(ids),
                round(delta["BLEU_GLEU"], 4),
                round(delta["ROUGE_L"], 4),
                round(delta["METEOR"], 4),
                "",
                round(delta["CIDEr_eval_print"], 4),
            ]
        )

    lines = [
        "# P2 retrieval ablation (495 queries, CoRaCMG metrics)",
        "",
        "| Setting | n | BLEU (GLEU) | ROUGE-L | METEOR | CIDEr |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, m in rows:
        lines.append(
            f"| {name} | {m['n']} | {m['BLEU_GLEU']:.2f} | {m['ROUGE_L']:.2f} | "
            f"{m['METEOR']:.2f} | {m['CIDEr_eval_print']:.3f} |"
        )
    lines.append(
        f"| Delta (on - off) | {len(ids)} | {delta['BLEU_GLEU']:+.2f} | "
        f"{delta['ROUGE_L']:+.2f} | {delta['METEOR']:+.2f} | "
        f"{delta['CIDEr_eval_print']:+.3f} |"
    )
    lines += [
        "",
        "BLEU is corpus-level GLEU (CoRaCMG tokenizer); ROUGE-L is the corpus-level",
        "rouge_score BootstrapAggregator F-measure; METEOR is the per-sentence NLTK mean;",
        "CIDEr uses CoRaCMG's custom tokenizer and CiderScorer on the eval.py scale (x10).",
    ]
    Path(args.output_md).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("written", args.output_csv)
    print("written", args.output_md)


if __name__ == "__main__":
    main()