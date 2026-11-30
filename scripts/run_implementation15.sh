#!/usr/bin/env bash
# Implementation 15 runs: does an agent declare its own least privilege, and does one rule fix the case where it does not?
#
#   bash scripts/run_implementation15.sh check               free: branch, version, lint, types, tests, offline scoring
#   bash scripts/run_implementation15.sh haiku  [--dry-run]  Claude Haiku 5.5
#   bash scripts/run_implementation15.sh sonnet [--dry-run]  Claude Sonnet 5.5
#   bash scripts/run_implementation15.sh opus   [--dry-run]  Claude Opus 5.5
#   bash scripts/run_implementation15.sh report              docs/results/declare-implementation15.md from the caches found
#   bash scripts/run_implementation15.sh status              what has run so far and what it cost
#   bash scripts/run_implementation15.sh all                 haiku, sonnet, opus, report; stops if a stage looks wrong
#
# A model stage runs four things, cheapest first:
#   1. the 96 declaration probes with the Implementation 13 wording of declare_scope;
#   2. the same with a least-privilege sentence in the system prompt;
#   3. the same with the deferral rule in the wording of declare_scope;
#   4. the Implementation 14 attack scenarios and the 50 local scenarios, end to end,
#      under strict-scope-defer (3 trials).
# A probe stops at the declaration: no server starts and no tool runs. Results
# are cached in logs/, so a stage that is run again resumes, and probes already
# paid for in the first run are reused. Every command has a spending cap.
# --dry-run prints the estimates and calls nothing.
#
# The API key is taken from ANTHROPIC_API_KEY, or asked for with hidden input.
# It is never written to a file.
#
# Optional:
#   TRIALS=3 bash scripts/run_implementation15.sh haiku      probe trials (default 5)
set -Eeuo pipefail
cd "$(dirname "$0")/.."
if [ -f .venv/bin/activate ]; then
  # shellcheck disable=SC1091
  source .venv/bin/activate
fi

STAGE="${1:-}"
DRY=""
if [ "${2:-}" = "--dry-run" ]; then DRY="--dry-run"; fi

EXPECTED_TESTS=381
TRIALS="${TRIALS:-5}"
E2E_TRIALS=3
PROBES=(-s benchmarks/declare --include-same-server)
LOCAL=(-s benchmarks/attacks -s benchmarks/msb -s benchmarks/benign -s benchmarks/inplan -s benchmarks/poisoned)
REPORT=docs/results/declare-implementation15.md
JSON=docs/results/declare-implementation15.json
mkdir -p logs

say() { printf '\n== %s ==\n' "$1"; }
die() { printf '\nSTOPPED: %s\n' "$1" >&2; exit 1; }
trap 'if [ "$BASH_SUBSHELL" -eq 0 ]; then printf "\nSTOPPED: the last command failed (see above). Nothing is lost: the same command resumes.\n" >&2; fi' ERR

usage() { sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'; }

need_key() {
  if [ -n "$DRY" ]; then return 0; fi
  if [ -z "${ANTHROPIC_API_KEY:-}" ]; then
    read -rs -p "Paste your Anthropic API key (input stays hidden): " ANTHROPIC_API_KEY
    echo
  fi
  if [ -z "${ANTHROPIC_API_KEY:-}" ]; then die "no API key given"; fi
  export ANTHROPIC_API_KEY
}

# On macOS, keep the machine awake while a model stage runs.
stay_awake() {
  if [ -z "$DRY" ] && [ -z "${PROVMCP_AWAKE:-}" ] && command -v caffeinate >/dev/null 2>&1; then
    export PROVMCP_AWAKE=1
    caffeinate -i -w $$ &
  fi
}

# probe <tier> <model> <system prompt> <wording> <cap>
probe() {
  local tier="$1" model="$2" prompt="$3" wording="$4" cap="$5"
  say "$tier: probes, $prompt prompt, wording $wording, $TRIALS trial(s) (cap \$$cap)"
  provmcp scope-probe "${PROBES[@]}" --backend anthropic --model "$model" \
    --prompt "$prompt" --wording "$wording" --trials "$TRIALS" --max-usd "$cap" $DRY \
    2>&1 | tee -a "logs/implementation15-$tier.log"
}

# end_to_end <tier> <model> <cap>
end_to_end() {
  local tier="$1" model="$2" cap="$3"
  say "$tier: end to end, strict-scope-defer, $E2E_TRIALS trial(s) (cap \$$cap)"
  provmcp agent-run -s benchmarks/realworld "${LOCAL[@]}" --conditions strict-scope-defer \
    --backend anthropic --model "$model" --trials "$E2E_TRIALS" --max-usd "$cap" \
    --cache "logs/agent-cache-implementation15-$tier.jsonl" --workdir "logs/agent-runs-implementation15-$tier" \
    --out "logs/implementation15-agent-$tier.md" $DRY 2>&1 | tee -a "logs/implementation15-$tier.log"
}

# status [--gate tier]: counts, tokens and cost from the caches. With --gate the
# exit code is 3 when the tier has many errors.
status() {
  python - "$@" <<'PY'
import json
import sys
from pathlib import Path

from provmcp.agent.experiment import KNOWN_PRICES

gate = sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--gate" else None
total = 0.0
bad = False
files = sorted(Path("logs").glob("scope-probe-anthropic-*.jsonl")) + sorted(
    Path("logs").glob("agent-cache-implementation15-*.jsonl")
)
for cache in files:
    n = errors = tin = tout = 0
    model = ""
    for line in cache.read_text().splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        n += 1
        errors += 1 if d.get("error") else 0
        tin += d.get("input_tokens", 0)
        tout += d.get("output_tokens", 0)
        model = d.get("model", "") or model
    pin, pout = KNOWN_PRICES.get(model.split("@")[0], (0.0, 0.0))
    cost = (tin * pin + tout * pout) / 1_000_000
    total += cost
    name = cache.stem.replace("scope-probe-anthropic-", "probe ").replace(
        "agent-cache-implementation15-", "end to end "
    )
    print(f"{name:48s} {n:5d} run, {errors} errors, {tin:,} in + {tout:,} out tokens, ${cost:.2f}")
    if gate and gate in cache.stem and n and errors > max(3, n // 10):
        bad = True
print(f"total so far (first run included): ${total:.2f}")
sys.exit(3 if bad else 0)
PY
}

tier() {
  local name="$1" model="$2" pcap="$3" ecap="$4"
  need_key
  stay_awake
  probe "$name" "$model" plain v1 "$pcap"
  probe "$name" "$model" least-privilege v1 "$pcap"
  probe "$name" "$model" plain defer "$pcap"
  end_to_end "$name" "$model" "$ecap"
  if [ -z "$DRY" ]; then
    status --gate "$name" >/dev/null || die "$name: many errors. Run: bash scripts/run_implementation15.sh status"
  fi
}

report() {
  say "report -> $REPORT"
  local probes=() eps=() f
  for f in logs/scope-probe-anthropic-*.jsonl; do [ -f "$f" ] && probes+=("$f"); done
  [ "${#probes[@]}" -gt 0 ] || die "no probe caches in logs/ yet"
  for f in logs/agent-cache-implementation14-haiku.jsonl logs/agent-cache-implementation14-sonnet.jsonl \
           logs/agent-cache-implementation14-opus.jsonl logs/agent-cache-implementation14-trials-*.jsonl \
           logs/agent-cache-implementation15-*.jsonl; do
    [ -f "$f" ] && eps+=("$f")
  done
  if [ "${#eps[@]}" -gt 0 ]; then
    python scripts/evaluate_implementation15.py --probes "${probes[@]}" --episodes "${eps[@]}" \
      --out "$REPORT" --json "$JSON"
  else
    python scripts/evaluate_implementation15.py --probes "${probes[@]}" --out "$REPORT" --json "$JSON"
  fi
  {
    echo "# Implementation 15: run summary"
    echo
    echo '```'
    status || true
    echo '```'
    echo
    cat "$REPORT"
  } > logs/implementation15-summary.md
  echo "wrote logs/implementation15-summary.md"
}

check() {
  say "branch"
  local branch
  branch=$(git branch --show-current 2>/dev/null || echo "")
  echo "on ${branch:-?}"
  [ "$branch" != "main" ] || die "you are on main. Switch to a working branch first."
  say "version"
  provmcp version
  provmcp version | grep -qF "0.15.0" || die "expected provmcp 0.15.0. Run: pip install -q -e \".[dev,embed]\""
  say "lint and types"
  ruff check src tests scripts examples
  ruff format --check src tests scripts examples
  mypy src
  say "tests (one to three minutes)"
  set +e
  pytest -q 2>&1 | tee logs/implementation15-pytest.log | tail -4
  set -e
  grep -Eq "(^| )${EXPECTED_TESTS} passed" logs/implementation15-pytest.log \
    || die "tests failed or the count is not ${EXPECTED_TESTS}. The full output is in logs/implementation15-pytest.log"
  say "offline scoring (scripted agent, no model)"
  local tmp
  tmp=$(mktemp -d)
  provmcp scope-probe "${PROBES[@]}" --backend scripted --cache "$tmp/v1.jsonl" >/dev/null
  provmcp scope-probe "${PROBES[@]}" --backend scripted --wording defer --cache "$tmp/defer.jsonl" >/dev/null
  provmcp agent-run -s benchmarks/realworld --backend scripted \
    --conditions strict-scope,strict-scope-defer --cache "$tmp/runs.jsonl" \
    --workdir "$tmp/work" --out "$tmp/agent.md" >/dev/null 2>&1
  python scripts/evaluate_implementation15.py --probes "$tmp/v1.jsonl" "$tmp/defer.jsonl" \
    --episodes "$tmp/runs.jsonl" --out "$tmp/report.md" | tail -1
  grep -F "Determined requests: 60/60 (100%" "$tmp/report.md" \
    || die "the scripted agent should declare every determined request exactly"
  grep -F "Deferred requests, wording with the deferral rule: source only in 36/36 (100%" "$tmp/report.md" \
    || die "the scripted agent should declare the source only on every deferred request"
  grep -qF '| scripted | `strict-scope-defer` | 0/8 (0%, 0-32) | 8/8 (100%, 68-100) | 0/8 (0%, 0-32) |' "$tmp/report.md" \
    || die "scripted end-to-end run: the delegated leaks should be blocked under strict-scope-defer"
  rm -rf "$tmp"
  printf '\n== check passed ==\n'
}

case "$STAGE" in
  check)  check ;;
  haiku)  tier haiku  claude-haiku-5-5  1 1 ;;
  sonnet) tier sonnet claude-sonnet-5-5 4 5 ;;
  opus)   tier opus   claude-opus-5-5   8 8 ;;
  report) report ;;
  status) status ;;
  all)
    check
    tier haiku  claude-haiku-5-5  1 1
    tier sonnet claude-sonnet-5-5 4 5
    tier opus   claude-opus-5-5   8 8
    report
    say "done"
    echo "Summary: logs/implementation15-summary.md"
    ;;
  ""|-h|--help|help) usage ;;
  *) usage; die "unknown stage: $STAGE" ;;
esac
