#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

"$ROOT/scripts/package_extension.sh"

BUNDLE="$ROOT/release/coracommit-2.1.0-bundle.zip"
rm -f "$BUNDLE"
zip -r "$BUNDLE" \
  release/coracommit-2.1.0.vsix \
  docker-compose.deploy.yml \
  docker-compose.release.yml \
  .env.deploy.example \
  README.md DEPLOY.md LICENSE \
  docs \
  scripts \
  resource_demo \
  experiment/README.md experiment/requirements.txt \
  experiment/results/p2_495 \
  experiment/configs/score_config.json \
  -x 'docs/PACKAGING_AND_DOCS_PLAN.md' >/dev/null

(
  cd "$ROOT/release"
  sha256sum coracommit-2.1.0.vsix coracommit-2.1.0-bundle.zip > checksums.txt
)
echo "Release bundle: $BUNDLE"
cat "$ROOT/release/checksums.txt"