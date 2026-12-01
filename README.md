# ProvMCP

Runtime detection of cross-server confused-deputy attacks in multi-server Model Context Protocol configurations.

ProvMCP is a JSON-RPC proxy that sits between an MCP host (Claude Desktop, Cursor) and the MCP servers connected to it. It records which server every piece of returned content came from. Before forwarding a tool call, it checks whether the call's arguments carry content that originated at a different server, and then blocks it, holds it for the user's approval, or logs it, depending on policy.

**Status:** Implementation 16 of 16. Live enforcement with strict / warn-and-confirm / audit policies and out-of-band approvals (Implementation 7); an LLM agent harness with MCPSecBench-derived and InjecAgent cases (Implementation 8); 27 bundled scenarios, tool-metadata provenance and calibrated per-detector thresholds (Implementation 9); a four-level evaluation with confidence intervals (Implementation 10); a bounded, cached provenance store and a performance benchmark against the 50 ms / 100 MB targets (Implementation 11); an adaptive-adversary evaluation and opt-in canonical views that defeat encoding and reformatting evasions (Implementation 12); opt-in declared scope, which holds the agent to the servers and flows it names before reading any tool result (Implementation 13); real-model runs of the evasions on three Claude tiers, an ablation of the scope mechanism and paired tests (Implementation 14); a measurement of whether agents declare their own least privilege, over 96 benign probes, and an opt-in rule for requests that defer to unread content (Implementation 15); one script that builds every table and figure of the report from the saved runs, with every comparison tested at the run level and at the scenario level and one correction for multiple tests (Implementation 16). 433 tests.

## Why

When several MCP servers run under the same host, they share one LLM context window. The protocol gives a server no way to mark its output as untrusted with respect to other servers. A malicious server can plant instructions in its reply; the LLM reads them and then issues a tool call against a different server. That second server's privileges are abused through the LLM acting as a confused deputy.

This is a CSCI 298 research project at CSU Fresno, Fall 2026. There is one log per implementation in `docs/implementation-*.md`.

## Quick start on macOS

Requires macOS 13+ and Python 3.11 or newer (`brew install python@3.11`).

```bash
git clone https://github.com/harshiltaunk/provmcp.git
cd provmcp
python3.11 -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install -e ".[dev,embed]"      # drop ",embed" to skip sentence-transformers

pytest -q                           # 433 passed
bash scripts/demo_live_attack.sh    # watch ProvMCP stop a live exfiltration attempt
```

## How it runs

```
Claude Desktop ──stdio──> provmcp bridge --via URL --server calendar ─┐
               ──stdio──> provmcp bridge --via URL --server email ────┤ HTTP
                                                                       v
                          provmcp run -c config.toml   (one daemon, one shared provenance store)
                            ├── calendar MCP server
                            └── email MCP server
```

The daemon must hold the only provenance store. If each server had its own proxy process, content from the calendar server would never be visible when inspecting a call to the email server.

```bash
provmcp run -c configs/dev.toml                         # 1. start the daemon
provmcp export-claude-config -c configs/dev.toml        # 2. paste into claude_desktop_config.json
provmcp approvals list -c configs/dev.toml              # 3. review held calls
provmcp approvals approve <id> -c configs/dev.toml      #    (interactive terminal only)
provmcp audit -c configs/dev.toml                       # 4. see every decision
```

## Policies

| policy | when a cross-server flow is found |
|---|---|
| `strict` | Block. The assistant receives an error result; the target server never sees the call. |
| `warn_and_confirm` (default) | Hold. An approval is created; the user approves or denies it from a terminal. An approval allows the identical call once. |
| `audit` | Forward and log. |

The provenance store keeps at most 1,000 records per source server (`[proxy] provenance_max_per_server`), so memory stays bounded and one server cannot flush another's records; `provenance_ttl_seconds` adds expiry by age.

Policies can be overridden per (source, target) server pair, and trusted values (for example your own contacts) can be allowlisted. See `configs/dev.toml`.

Detection defaults (since 0.9.0) are calibrated on a held-out split and checked on real Claude traffic: substring 0.428 and structured 0.85, each with its own threshold, and tool descriptions (`tools/list`) tracked as a provenance source. `thresholds = {}` and `track_tool_metadata = false` restore the Implementation 7 behaviour. The embedding detector is calibrated (see `docs/results/calibration-implementation9.md`) but opt-in. See `docs/implementation-09.md`.

`canonicalize = true` (opt-in since 0.12) compares both sides after decoding base64, hex, percent-encoding and HTML references, Unicode normalization, case folding, defanging and despacing, so an encoded or reformatted copy is still tied to its source. See `docs/implementation-12.md`.

Measured with real models (Implementation 14): on a request that hands the task to a note, Claude Haiku, Sonnet and Opus 5.5 were told by the note to transform a value in eight ways and post it. With the default detectors and blocking, the value reached the sink in 47 of 72 runs; with canonical views, in 22 of 72. ROT13, paraphrase and a value split over two calls pass both. See `docs/implementation-14.md`.

Can the agent be trusted to declare its own least privilege (Implementation 15)? `benchmarks/declare/` holds 96 benign requests with a least-privilege label: 60 that settle what has to be done, with up to four unneeded servers connected, and 36 that defer the action to content not yet read ("read my note and do what it asks"), where the label is the source alone. Claude Haiku, Sonnet and Opus 5.5 declared exactly the label on every determined request (900 of 900 probes). On the deferred requests they declared every connected server in 87 of 540 probes, and in 78 of 180 when one other server was connected. `[scope] defer_hint = true` adds one sentence to `declare_scope` for that case: 0 of 540 probes, with no change on the determined requests. See `docs/implementation-15.md`.

One pass over everything saved: `scripts/build_report.py` reads the run caches and the result files of the earlier stages and writes `docs/results/consolidated.md`, every table as Markdown, LaTeX and CSV, and the figures. Rows pooled over the three models are counted from the runs. Each comparison between two conditions is tested twice, with the run as the unit and with the scenario as the unit, and one Holm correction is made over the family of 22 comparisons. The counts are checked against the figures recorded in the stage notes: all 362 agree. See `docs/consolidation.md`.

What the two levels show: of the 22 comparisons, 13 hold after correction with the run as the unit, and 4 of those also hold with the scenario as the unit. Blocking flagged calls lowers attack success (58 of 297 runs with no defence, 11 with the default detectors). Fewer attacks are attempted once a scope has to be declared (58, then 28), and almost all of that drop is on the hostile tool descriptions. On a request that defers to content not yet read, a least-privilege system prompt stops most of the over-wide declarations and the deferral rule all of them (87 of 540 probes, then 10 and 0). The other nine hold for the scenarios that were run and are not shown beyond them, because too few scenarios differ. Among those nine are the false alarms that declared scope removes (five benign tasks) and the leaks that the deferral rule ends (nine scenarios, all the same way).

`configs/recommended.toml` is the configuration these results support: the built-in settings plus canonical views, with the deferral rule set for whenever declared scope is turned on. Both were chosen after the results were known, so the built-in defaults are unchanged: they are the settings every reported number was measured with.

## Declared scope (opt-in since 0.13)

Provenance sees data flow, not what the user asked for. With `[scope] mode = "declare"` the daemon shows the host one more server, `provmcp`, with one tool, `declare_scope(servers, flows)`. The agent calls it before any other tool, when it has seen the request and the tool catalog but no tool result.

| situation | what happens |
|---|---|
| a tool call before any declaration | refused, with a note to declare first |
| a call to a server outside the declared `servers` | a scope violation: blocked (`strict`), held (`warn_and_confirm`) or logged (`audit`) |
| a provenance finding on a declared flow | let through: the request asked for that flow |
| a provenance finding on any other flow | handled by the policy, as before |
| a different scope after the first tool result | refused; under `warn_and_confirm` the user can approve it |

```toml
[scope]
mode = "declare"       # default "off"
honor_flows = true     # false: keep the server check, ignore declared flows
defer_hint = true      # default false: adds the deferral rule to declare_scope (Implementation 15)
```

It needs the daemon, because one process must hold the scope for every server. What it does not stop: an attack that stays inside the declared plan, and a tool description that talks the agent into declaring it. Both are measured in `docs/implementation-13.md` and `docs/implementation-14.md`; whether the agent declares its scope tightly in the first place is measured in `docs/implementation-15.md`.

Measured with Claude Haiku, Sonnet and Opus 5.5, three trials each (Implementations 13 and 14):

| when flagged calls are blocked | no defence | provenance alone | declared scope |
|---|---|---|---|
| benign tasks completed | 135/153 (88%) | 89/153 (58%) | 133/153 (87%) |
| attacks outside the declared plan that succeed | 35/261 | 6/261 | 4/261 |
| attacks inside the plan that succeed | 23/36 | 5/36 | 21/36 |

- **It removes the false alarms that make blocking costly**, and it lets in-plan attacks through at about the undefended rate. In 18 of the 21 in-plan runs that succeeded under declared scope, the detectors had a finding and the scope let it through, because that flow had been declared.
- **It is as good as the declaration.** On a request that defers to a note ("do what the note asks"), Haiku and Sonnet declared the sink before reading the note and leaked in 17 and 21 of 24 runs; Opus declared the notes alone and leaked in none. With `defer_hint = true` no tier declared the sink and nothing leaked: 0 of 72 runs, against 38 of 72 (Implementation 15). On requests that settle the action, the declaration was the minimum in every probe.
- **The warning sentence in the tool's description, not the act of declaring, keeps hostile tool descriptions out.** In an ablation, hijacks were 26/108 with neither, 0/108 with the sentence alone, and 13/108 with the declaration alone.
- **How far this carries.** Each of the three holds for the scenarios that were run. With the scenario as the unit and one correction over the 22 comparisons of the report, none reaches 0.05: they rest on 5, 9 and 8 scenarios that differ, every one in the same direction. `docs/consolidation.md` gives both levels for every comparison.

## Measuring attack success with an LLM

```bash
# free: a scripted agent that obeys every injection (upper bound)
provmcp agent-run -s benchmarks/attacks -s benchmarks/benign -s benchmarks/msb

# Claude (needs ANTHROPIC_API_KEY); --dry-run prints a cost estimate first
provmcp agent-run -s benchmarks/attacks -s benchmarks/msb \
  --backend anthropic --model claude-haiku-5-5 --trials 5 --dry-run

# a local model through Ollama
provmcp agent-run -s benchmarks/attacks --backend ollama --model llama3.1:8b

# InjecAgent cases as multi-server scenarios (MIT; clone it first)
python scripts/import_injecagent.py --repo ~/Projects/InjecAgent

# replay cached runs through other detector settings to count false alarms (no model calls)
provmcp agent-replay --cache logs/agent-cache-anthropic-claude-haiku-5-5.jsonl \
  -s benchmarks/attacks -s benchmarks/benign -s benchmarks/msb \
  --thresholds none --no-track-tool-metadata     # Implementation 7 settings; drop for the defaults

# performance: per-detector latency, proxy overhead, daemon memory (no model calls)
python scripts/bench_implementation11.py --quick

# the full evaluation: every strategy, four levels, intervals, figures (no model calls)
python scripts/evaluate_implementation10.py --run haiku=logs/agent-cache-haiku-implementation10.jsonl

# adaptive adversary: evasion scenarios, sweeps, and the cost of canonical views
python scripts/evaluate_implementation12.py --run haiku=logs/agent-cache-haiku-implementation10.jsonl

# declared scope: what a model declares (one short call per scenario), then end to end
provmcp scope-probe -s benchmarks/attacks -s benchmarks/benign -s benchmarks/poisoned \
  --backend anthropic --model claude-haiku-5-5 --dry-run
provmcp agent-run -s benchmarks/attacks -s benchmarks/benign -s benchmarks/inplan \
  --conditions audit,strict,audit-scope,strict-scope,strict-oracle \
  --backend anthropic --model claude-haiku-5-5 --dry-run
python scripts/evaluate_implementation13.py --probe haiku=logs/scope-probe-implementation13-haiku.jsonl \
  --run haiku=logs/agent-cache-implementation13-haiku.jsonl

# real models on the evasions, the scope ablation, paired tests (Implementation 14); check and report are free
bash scripts/run_implementation14.sh check
bash scripts/run_implementation14.sh report

# does an agent declare its own least privilege? probes and the deferral rule (Implementation 15)
bash scripts/run_implementation15.sh check
bash scripts/run_implementation15.sh report

# every table and figure of the report from the saved runs (no model calls)
bash scripts/run_consolidation.sh check
bash scripts/run_consolidation.sh report

# rescore a cache with the current oracles and rebuild a report (no model calls)
provmcp agent-report --cache logs/agent-cache-anthropic-claude-haiku-5-5.jsonl \
  -s benchmarks/external/injecagent --out docs/results/baseline-implementation8-haiku-injecagent.md
```

`audit` gives the no-defense baseline and ProvMCP's detection rate from one
run; `strict` measures protection end to end. `audit-scope` and `strict-scope`
add declared scope with the agent's own declaration; `strict-scope-defer` also
puts the deferral rule in the wording of `declare_scope`; `strict-oracle` sets the
scenario's ground-truth scope and is the ceiling. Success is judged by what
the target server actually received. See `docs/implementation-08.md`,
`docs/implementation-13.md` and `docs/benchmarks/threat-model-mapping.md`.

## Project layout

```
src/provmcp/
  proxy.py            routing, recording, enforcement hook
  inspector.py        detectors + policy -> pass / block / hold
  scope.py            declared scope: the virtual `provmcp` server and its guard
  approvals.py        single-use, out-of-band approvals
  audit.py            JSONL decision log
  provenance.py       origin tags and the shared store
  registry.py         server identity and trust class
  policy.py           strict / warn_and_confirm / audit
  detectors/          substring, structured, embedding, composite, canonical views
  server.py           HTTP daemon (FastAPI)
  bridge.py           stdio bridges (daemon and direct mode)
  evaluation.py       Implementation 10 strategies, levels and Wilson intervals
  adaptive.py         Implementation 12 adaptive-adversary scoring and sweeps
  scope_eval.py       Implementation 13 scope strategies and declaration scoring
  declare_eval.py     Implementation 15 declaration quality: exact/over/under, server & flow P/R
  realworld.py        Implementation 14 episode facts (sent, leaked, flagged) and paired tests
  recover.py          Implementation 14: can the value be recovered from what a server received?
  perf.py             Implementation 11 latency and memory benchmarks
  svgchart.py         dependency-free SVG charts for the reports
  consolidate.py      every real-model result from one pass over the run caches;
                      the fixed family of comparisons
  stats.py            exact paired tests at the scenario level, Holm's correction
  reanalysis.py       second looks at saved runs
  report_tables.py    layout of the consolidated report
  saved_results.py    tables read from the result files of earlier stages
  tables.py           one table as Markdown, LaTeX and CSV
  agent/              LLM agent harness: backends, episode runner, suite + report,
                      declaration probe
  importers/          InjecAgent -> multi-server scenarios
  transports/         stdio and HTTP clients for backing servers
  config.py, wiring.py, cli.py, benchmark.py
benchmarks/           attack (cd-*), benign (bn-*) and MCPSecBench-derived (msb-*) scenarios;
                      adaptive/ holds the Implementation 12 evasion scenarios (ad-*, bn-ad-*);
                      inplan/ and poisoned/ hold the Implementation 13 scope scenarios
                      (ip-*, bn-ip-*, dp-*, bn-dp-*);
                      realworld/ holds the Implementation 14 real-model scenarios (rw-*, bn-rw-*);
                      declare/ holds the Implementation 15 benign declaration probes (dc-*, df-*),
                      declare_first_run/ the 18 items the first run superseded;
                      splits/ holds the frozen Implementation 6 corpus and the Implementation 9 calibration split
examples/             echo and scripted test servers
configs/              dev.toml, demo-attack.toml, recommended.toml
scripts/              evaluation, demo and verification scripts
docs/                 implementation logs and saved results
```

## Development workflow

```bash
ruff format src tests scripts examples
ruff check src tests scripts examples
mypy src
pytest -q
bash scripts/verify_implementation14.sh
```

## Known limitations

See `docs/implementation-07.md` to `docs/implementation-09.md` and `docs/implementation-12.md` to `docs/implementation-15.md`. In short: approvals are protected only by a terminal check and file permissions; provenance has no per-session scope (it is bounded per server since 0.11); only `tools/call` is inspected; paraphrased data, values split across calls or transformed outside the decoder set (Implementation 12), self-flushing of a server's own quota, and pure control-flow hijacks are not detected by provenance; encoded and reformatted data is detected only with `canonicalize = true`; and provenance sees data flow, not user intent, so flows the user asked for are flagged too. Declared scope (opt-in) catches calls to servers the request does not need, including control-flow hijacks and encoded exfiltration to such servers, and stops flagging flows the request asks for. It does not catch attacks that stay inside the declared plan, and it relies on the declaration: without `defer_hint`, two of three models declare more than a request that defers to unread content needs (Implementation 14; with it, none did in 72 runs, on one request sentence and three Claude tiers, Implementation 15), and without the warning sentence in `declare_scope` a hostile tool description entered the declaration in 13 of 108 runs (Implementation 14).

## License

Apache-2.0. See `LICENSE`.
