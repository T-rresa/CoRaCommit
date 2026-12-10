#!/usr/bin/env bash
# End-to-end mock-mode smoke test: health -> retrieval -> generation ->
# feedback -> leaderboard. Requires ALLOW_MOCK_LLM=true in .env.
#
#   ./scripts/smoke_e2e.sh
set -euo pipefail

ENV_FILE="${ENV_FILE:-.env}"

env_port() {
  local name="$1" default="$2" value=""
  if [ -f "$ENV_FILE" ]; then
    value="$(grep -E "^${name}=" "$ENV_FILE" | tail -n 1 | cut -d= -f2- | tr -d '\r')"
  fi
  printf '%s' "${value:-$default}"
}

RETRIEVAL_PORT="$(env_port RETRIEVAL_PORT 8000)"
EVALUATION_PORT="$(env_port EVALUATION_PORT 8001)"
NODE_API_PORT="$(env_port NODE_API_PORT 3001)"
API="http://127.0.0.1:${NODE_API_PORT}/api"

check() {
  local name="$1" url="$2"
  if curl -fsS --max-time 10 "$url" >/dev/null; then
    echo "OK   $name"
  else
    echo "FAIL $name  $url" >&2
    return 1
  fi
}

echo "== health =="
check "retrieval backend" "http://127.0.0.1:${RETRIEVAL_PORT}/api/health"
check "evaluation backend" "http://127.0.0.1:${EVALUATION_PORT}/api/health"
check "node api" "${API}/health"

echo "== retrieval =="
search="$(curl -fsS --max-time 60 -X POST "${API}/similarity-search" \
  -H "Content-Type: application/json" \
  -d '{"diff":"diff --git a/a.txt b/a.txt\n+hello"}')"
echo "$search" | grep -q '"matches"' || { echo "FAIL similarity-search: $search" >&2; exit 1; }
echo "OK   similarity-search"

echo "== generation (mock) =="
generation="$(curl -fsS --max-time 180 -X POST "${API}/commit-suggestion" \
  -H "Content-Type: application/json" \
  -d '{"diff":"diff --git a/a.txt b/a.txt\n+hello","models":[{"name":"mock-model"}],"template":"conventional","language":"English","format":"conventional","mockLLM":true}')"
echo "$generation" | grep -q '"suggestions"' || { echo "FAIL generation: $generation" >&2; exit 1; }
echo "$generation" | grep -q '\[MOCK:mock-model\]' || { echo "FAIL mock prefix: $generation" >&2; exit 1; }
echo "OK   generation returned a mock suggestion"

echo "== feedback =="
now="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
feedback="$(curl -fsS --max-time 30 -X POST "${API}/feedback/commit" \
  -H "Content-Type: application/json" \
  -d "{\"user_id\":\"smoke-test\",\"models_requested\":[{\"name\":\"mock-model\"}],\"candidates\":[{\"model\":\"mock-model\",\"message\":\"[MOCK:mock-model] smoke\"}],\"selected_model\":\"mock-model\",\"final_message\":\"[MOCK:mock-model] smoke\",\"is_edited\":false,\"timestamp\":\"${now}\",\"example_ids\":[],\"diff\":\"diff --git a/a.txt b/a.txt\\n+hello\"}")"
echo "$feedback" | grep -q 'session_id' || { echo "FAIL feedback: $feedback" >&2; exit 1; }
echo "OK   feedback saved"

echo "== leaderboard =="
rankings="$(curl -fsS --max-time 15 "${API}/models/ranking")"
echo "$rankings" | grep -q '"rankings"' || { echo "FAIL rankings: $rankings" >&2; exit 1; }
echo "OK   leaderboard endpoint responded"

echo ""
echo "Mock-mode end-to-end smoke test passed."