# -*- coding: utf-8 -*-
"""Compare P2-tool with and without retrieval on the 495-query test set.

Both inputs must come from run_p2_tool_generation.py with the same model and
decoding settings; the only difference is whether exemplars are included.

Outputs a paper-ready table with per-setting means and paired bootstrap 95%
confidence intervals for the on-minus-off difference.
"""

import argparse
import csv
import json
import statistics
import sys
from pathlib import Path

import numpy as np
import sacrebleu
from nltk import word_tokenize
from nltk.translate import meteor_score
from pycocoevalcap.cider.cider import Cider as PyCider
from pycocoevalcap.tokenizer.ptbtokenizer import PTBTokenizer
from rouge_score import rouge_scorer

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from score_p2_tool_table3 import norm  # noqa: E402

METRICS = ["BLEU", "ROUGE-L", "METEOR", "CIDEr"]


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def load_success(path):
    return {
        str(r["id"]): r
        for r in read_jsonl(path)
        if r.get("status") == "success" and r.get("pred") is not None
    }


def per_query_scores(refs, preds):
    rouge = rouge_scorer.RougeScorer(["rougeL"], use_stemmer=False)
    bleu, rouge_l, meteor = [], [], []
    for ref, pred in zip(refs, preds):
        ref_n, pred_n = norm(ref), norm(pred)
        if not ref_n or not pred_n:
            bleu.append(0.0)
            rouge_l.append(0.0)
            meteor.append(0.0)
            continue
        bleu.append(
            float(
                sacrebleu.sentence_bleu(
                    pred_n,
                    [ref_n],
                    tokenize="13a",
                    smooth_method="exp",
                    use_effective_order=True,
                ).score
            )
        )
        rouge_l.append(
            float(rouge.score(ref_n, pred_n)["rougeL"].fmeasure * 100.0)
        )
        meteor.append(
            float(
                meteor_score.single_meteor_score(
                    word_tokenize(ref_n), word_tokenize(pred_n)
                )
                * 100.0
            )
        )

    ptb = PTBTokenizer()
    gts = ptb.tokenize(
        {str(i): [{"caption": norm(r)}] for i, r in enumerate(refs)}
    )
    res = ptb.tokenize(
        {str(i): [{"caption": norm(p)}] for i, p in enumerate(preds)}
    )
    _, cider_scores = PyCider().compute_score(gts, res)
    cider = [float(x) for x in cider_scores]
    return {
        "BLEU": bleu,
        "ROUGE-L": rouge_l,
        "METEOR": meteor,
        "CIDEr": cider,
    }


def bootstrap_delta(off, on, seed=42, rounds=10000):
    off_a = np.asarray(off, dtype=float)
    on_a = np.asarray(on, dtype=float)
    rng = np.random.default_rng(seed)
    n = len(off_a)
    deltas = []
    for _ in range(rounds):
        idx = rng.integers(0, n, n)
        deltas.append(float(on_a[idx].mean() - off_a[idx].mean()))
    return np.percentile(deltas, [2.5, 97.5]).tolist()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--off",
        default=str(
            SCRIPT_DIR.parent / "outputs" / "leakage" / "p2_tool_495_noretrieval.jsonl"
        ),
    )
    parser.add_argument(
        "--on",
        default=str(
            SCRIPT_DIR.parent / "outputs" / "leakage" / "p2_tool_495_5ex.jsonl"
        ),
    )
    parser.add_argument(
        "--output-csv",
        default=str(SCRIPT_DIR.parent / "results" / "p2_495" / "retrieval_ablation.csv"),
    )
    parser.add_argument(
        "--output-md",
        default=str(SCRIPT_DIR.parent / "results" / "p2_495" / "retrieval_ablation.md"),
    )
    args = parser.parse_args()

    off = load_success(args.off)
    on = load_success(args.on)
    ids = sorted(set(off) & set(on), key=lambda x: int(x) if x.isdigit() else x)
    if not ids:
        raise SystemExit("No common successful ids between the two conditions.")
    refs = [off[i].get("label", "") for i in ids]
    off_scores = per_query_scores(refs, [off[i].get("pred", "") for i in ids])
    on_scores = per_query_scores(refs, [on[i].get("pred", "") for i in ids])

    rows = []
    for name, scores in (("P2-off (no retrieval)", off_scores), ("P2-on (top-5)", on_scores)):
        rows.append(
            (name, len(ids), {m: statistics.mean(scores[m]) for m in METRICS})
        )

    deltas = {}
    cis = {}
    for m in METRICS:
        deltas[m] = statistics.mean(on_scores[m]) - statistics.mean(off_scores[m])
        cis[m] = bootstrap_delta(off_scores[m], on_scores[m])
    rows.append(("Delta (on - off)", len(ids), deltas))

    Path(args.output_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["setting", "n"] + METRICS)
        for name, n, vals in rows:
            w.writerow([name, n] + [round(vals[m], 4) for m in METRICS])

    lines = [
        "# P2 retrieval ablation (495 queries)",
        "",
        "| Setting | n | BLEU | ROUGE-L | METEOR | CIDEr |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, n, vals in rows[:2]:
        lines.append(
            f"| {name} | {n} | {vals['BLEU']:.2f} | {vals['ROUGE-L']:.2f} | "
            f"{vals['METEOR']:.2f} | {vals['CIDEr']:.2f} |"
        )
    lines.append(
        f"| Delta (on - off) | {len(ids)} | "
        f"{deltas['BLEU']:+.2f} [{cis['BLEU'][0]:+.2f}, {cis['BLEU'][1]:+.2f}] | "
        f"{deltas['ROUGE-L']:+.2f} [{cis['ROUGE-L'][0]:+.2f}, {cis['ROUGE-L'][1]:+.2f}] | "
        f"{deltas['METEOR']:+.2f} [{cis['METEOR'][0]:+.2f}, {cis['METEOR'][1]:+.2f}] | "
        f"{deltas['CIDEr']:+.2f} [{cis['CIDEr'][0]:+.2f}, {cis['CIDEr'][1]:+.2f}] |"
    )
    lines += [
        "",
        "BLEU, ROUGE-L, and METEOR are reported on a 0-100 scale; CIDEr is the raw 0-10 score.",
        "Brackets are paired bootstrap 95% confidence intervals for the mean difference.",
    ]
    Path(args.output_md).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("written", args.output_csv)
    print("written", args.output_md)


if __name__ == "__main__":
    main()