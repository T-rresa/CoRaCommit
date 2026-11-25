# -*- coding: utf-8 -*-
"""Score the three baseline extensions and P2-tool on the 495 test ids
with the Table 3 metric pipeline."""

import argparse
import csv
import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))
from score_p2_tool_table3 import metrics  # noqa: E402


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


def plugin_predictions(aligned, ids, plugin_name):
    refs, preds = [], []
    for sid in ids:
        row = aligned[sid]
        result = next(
            (p for p in row.get("plugin_results", []) if p.get("plugin_name") == plugin_name),
            None,
        )
        refs.append(row.get("ground_truth", ""))
        preds.append((result or {}).get("generated_message", ""))
    return refs, preds


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--aligned",
        default=str(SCRIPT_DIR.parent / "inputs" / "aligned" / "comapre_merged_aligned_945.jsonl"),
    )
    parser.add_argument(
        "--test",
        default=str(SCRIPT_DIR.parent / "outputs" / "leakage" / "leakage_test_495.jsonl"),
    )
    parser.add_argument(
        "--p2-on",
        default=str(SCRIPT_DIR.parent / "outputs" / "leakage" / "p2_tool_495_5ex.jsonl"),
    )
    parser.add_argument(
        "--p2-off",
        default=str(SCRIPT_DIR.parent / "outputs" / "leakage" / "p2_tool_495_noretrieval.jsonl"),
    )
    parser.add_argument(
        "--output-csv",
        default=str(SCRIPT_DIR.parent / "results" / "p2_495" / "p2_495_comparison_table3.csv"),
    )
    parser.add_argument(
        "--output-md",
        default=str(SCRIPT_DIR.parent / "results" / "p2_495" / "p2_495_comparison_table3.md"),
    )
    args = parser.parse_args()

    ids = [str(r["id"]) for r in read_jsonl(args.test)]
    aligned = {str(r["id"]): r for r in read_jsonl(args.aligned)}
    missing = [sid for sid in ids if sid not in aligned]
    if missing:
        raise SystemExit(f"{len(missing)} test ids missing from aligned file")

    rows = []
    for label, plugin_name in (
        ("Auto Commit Message", "auto_commit"),
        ("AI Commit", "ai-commit"),
        ("Commit Sage", "commit_sage"),
    ):
        refs, preds = plugin_predictions(aligned, ids, plugin_name)
        rows.append((label, len(ids), metrics(refs, preds)))

    for label, path in (
        ("CoRaCommit (P2 top-5)", args.p2_on),
        ("CoRaCommit (no retrieval)", args.p2_off),
    ):
        results = load_success(path)
        refs = [aligned[sid].get("ground_truth", "") for sid in ids]
        preds = [results[sid].get("pred", "") for sid in ids]
        rows.append((label, len(ids), metrics(refs, preds)))

    Path(args.output_csv).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["setting", "n", "BLEU", "CIDEr", "METEOR", "ROUGE-L"])
        for label, n, m in rows:
            w.writerow(
                [
                    label,
                    n,
                    round(m["BLEU"], 4),
                    round(m["CIDEr_table3"], 4),
                    round(m["METEOR"], 4),
                    round(m["ROUGE_L"], 4),
                ]
            )

    lines = [
        "# P2 comparison on 495 test queries (Table 3 metrics)",
        "",
        "| Extension | n | BLEU | CIDEr | METEOR | ROUGE-L |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for label, n, m in rows:
        lines.append(
            f"| {label} | {n} | {m['BLEU']:.2f} | {m['CIDEr_table3']:.3f} | "
            f"{m['METEOR']:.2f} | {m['ROUGE_L']:.2f} |"
        )
    lines += [
        "",
        "BLEU, METEOR, and ROUGE-L are on a 0-100 scale; CIDEr is raw 0-10.",
    ]
    Path(args.output_md).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    print("written", args.output_csv)
    print("written", args.output_md)


if __name__ == "__main__":
    main()