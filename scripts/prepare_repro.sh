#!/usr/bin/env bash
# Materialize the experiment inputs referenced by docs/REPRODUCE.md from the
# tracked files under experiment/results/p2_495/.
#
#   ./scripts/prepare_repro.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/experiment/results/p2_495"
LEAK="$ROOT/experiment/outputs/leakage"
PLUGIN="$ROOT/experiment/outputs/plugin_comparison"

mkdir -p "$LEAK" "$PLUGIN"

for f in leakage_test_495.jsonl p2_tool_495_5ex.jsonl p2_tool_495_noretrieval.jsonl; do
  if [ ! -f "$SRC/$f" ]; then
    echo "Missing tracked input: $SRC/$f" >&2
    exit 1
  fi
  cp "$SRC/$f" "$LEAK/$f"
done

if [ ! -f "$SRC/top5_p2_strict_495.jsonl.gz" ]; then
  echo "Missing tracked input: $SRC/top5_p2_strict_495.jsonl.gz" >&2
  exit 1
fi
gzip -dc "$SRC/top5_p2_strict_495.jsonl.gz" > "$LEAK/top5_p2_strict_495.jsonl"

cp "$SRC/merged_aligned_945_scored_hf.jsonl" \
   "$PLUGIN/merged_aligned_945_scored_hf.jsonl"

for f in "$LEAK/leakage_test_495.jsonl" \
         "$LEAK/top5_p2_strict_495.jsonl" \
         "$LEAK/p2_tool_495_5ex.jsonl" \
         "$LEAK/p2_tool_495_noretrieval.jsonl" \
         "$PLUGIN/merged_aligned_945_scored_hf.jsonl"; do
  printf '%-72s %s lines\n' "${f#$ROOT/}" "$(wc -l < "$f")"
done

echo ""
echo "Inputs prepared. Next:"
echo "  conda activate coracommit_env"
echo "  python experiment/scripts/score_p2_test_plugins_coracmg.py"
echo "  python experiment/scripts/score_p2_ablation_coracmg.py"