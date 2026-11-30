# Related work and where ProvMCP sits

All claims below are paraphrased from the cited papers; see each arXiv id for
the original. This file is the novelty map for the report: what exists, and
what ProvMCP adds that it does not duplicate.

## Cross-server data flow in MCP

- **MCPHunt** (arXiv 2604.27819) is a controlled benchmark for non-adversarial
  credential propagation across multi-server MCP trust boundaries, scored by
  canary string matching. It reports a prompt mitigation that lowers
  policy-violating propagation, but it explicitly does not test data-flow-aware
  defences, and the agent does not declare its own scope. ProvMCP is the
  data-flow-aware defence MCPHunt motivates, and Implementation 15 measures the
  self-declaration MCPHunt does not have.
- **MCP attack benchmarks** — MCPSecBench, MCP-SafetyBench (arXiv 2512.15163),
  AgentGate-Bench, AgentDefense-Bench — catalogue attacks and, in several cases,
  a benign false-positive set. ProvMCP's contribution is not another attack
  catalogue; the benign declaration probe set measures a property none of these
  target.

## Least privilege and capability scoping for agents

- **MiniScope** (arXiv 2512.11147) enforces least privilege by reconstructing a
  permission hierarchy over tool calls, deterministically, at low latency.
- **Dynamic Capability Scoping** (arXiv 2607.22445, AIWILD @ ICML 2026) proposes
  role ceilings, a task-context classifier and policy-derived prohibitions, and
  an observe-only mode that records permission requests inconsistent with task
  context.
- **"Capability Gates Are Not Authorization" / ScopeGate** (arXiv 2606.28679)
  shows confused-deputy failures in agent frameworks and argues for a
  deterministic, fail-closed per-call value-authorization gate.

These produce or enforce a scope without trusting the model to produce it.
ProvMCP's `declare_scope` deliberately trusts the agent to declare its own
scope in-band through an MCP tool, so the open question is how reliable that is.
Implementation 15 measures it across three model tiers and ties what is declared to
what the defence then stops, which none of the above report.

## Measuring a self-report property of frontier agents

- **OverclaimBench** (arXiv 2609.20812) measures whether coding agents overclaim
  task completion relative to their own transcript.
- **"Not Self-Decidable"** (arXiv 2610.04699) measures whether models can draw
  the boundary of what an agent verifier can check, and finds bidirectional
  over- and under-claiming that is model- and domain-dependent.

These set the method template — over- vs under-claim rates, agreement, model
dependence — for a different object. Implementation 15 applies it to least-privilege scope
declaration in a security setting, which neither covers.

## Simple prompt-level defences, and false positives

- **PromptArmor** (arXiv 2507.15219) and **minimize & sanitize** (arXiv
  2510.05244) report that simple, model-agnostic defences reach strong
  security-utility trade-offs on AgentDojo and related benchmarks. This is the
  backdrop for Implementation 15's one-line least-privilege nudge baseline and for Implementation
  14's finding that the warning sentence, not the mechanism, stopped the
  tool-description hijacks.
- **Re-evaluating prompt-injection detectors** (arXiv 2610.03448) finds
  false-positive rates on benign tool outputs ranging from near zero to over
  90%, stable across agent benchmarks. It measures detectors on tool outputs;
  ProvMCP's false alarms come from legitimate cross-server flows, and declared
  scope is the lever that removes them (Implementations 13–14).
- **The Autonomy Tax** (arXiv 2603.19423) argues single-turn defence metrics
  hide multi-step agent failures, supporting ProvMCP's multi-step, real-model
  evaluation.

## Foundations the project builds on

AgentDojo (arXiv 2406.13352), InjecAgent, CaMeL (arXiv 2503.18813) and Conseca
(arXiv 2501.17070) are the information-flow and planning defences the earlier
implementations position against; see `docs/implementation-13.md` for that mapping.

## The one-line statement of novelty

To our knowledge, no prior work measures whether frontier MCP agents, asked to
declare their own least-privilege scope in-band, do so correctly — exact, over,
or under — and separates requests that settle the action from requests that
defer it to content not yet read, where the declaration decides whether a
cross-server confused-deputy defence holds. That measurement, on a
reproducible benign probe set, with one opt-in rule for the deferred case
tested end to end, is Implementation 15's contribution.

## What the measurement found

On 60 requests that settle the action, Claude Haiku, Sonnet and Opus 5.5
declared exactly the minimal scope in every probe: 2,700 of 2,700 over three
arms. On 36 requests that defer the action to unread content, they declared
every connected server in 87 of 540 probes under the Implementation 13 wording, in 10 of
540 with a general least-privilege sentence in the system prompt, and in 0 of
540 with the deferral rule. End to end, leaks on the Implementation 14 delegated
scenarios went from 38 of 72 runs to 0 of 72. The numbers, the paired tests
and the limits (one author, one request sentence end to end, three tiers of
one provider, ceilings) are in `docs/implementation-15.md`.
