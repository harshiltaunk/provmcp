"""Every real-model result of the report, from one pass over the saved runs.

Each earlier stage wrote its own report, and the rows pooled over the three models were
added up by hand. This module reads the run caches once and builds, for every experiment:

- the counts per model and pooled, as `Rate`s with 95% Wilson intervals;
- every comparison between two conditions, tested at the run level and at the scenario
  level (`provmcp.stats`), so that one correction can be made over the whole family;
- the second looks of `provmcp.reanalysis`;
- calls, tokens and cost.

No model is called. The caches are told apart by file name, because several of them hold
runs with the same cache key: the ablation and the three-trial runs both contain the
poisoned catalogs under `audit`, for example, and they are different runs.

    stage 13   agent-cache-<stage>13-<tier>.jsonl          only counted for usage
    stage 14   agent-cache-<stage>14-<tier>.jsonl          evasions and the ablation
               agent-cache-<stage>14-trials-<tier>.jsonl   five conditions, local scenarios
    stage 15   agent-cache-<stage>15-<tier>.jsonl          end to end under the deferral rule
    probes     scope-probe-<stage>13-<tier>.jsonl          only counted for usage
               scope-probe-anthropic-*.jsonl               the declaration study

`<stage>` is whatever word the repository uses for a stage, so the caches are found under
either naming.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from provmcp.agent.experiment import KNOWN_PRICES, episode_key, load_cache, rescore
from provmcp.agent.probe import ProbeResult, load_probes
from provmcp.agent.runner import EpisodeResult
from provmcp.benchmark import Scenario, load_scenarios
from provmcp.config import DetectionConfig
from provmcp.declare_eval import DEFERRED, DETERMINED, ProbeScore, score_all
from provmcp.evaluation import Rate
from provmcp.realworld import EpisodeFacts, Paired, complete_cases, facts, paired, replay_flags
from provmcp.reanalysis import (
    DELEGATED_OUTCOMES,
    PASSED_ROUTES,
    UNSENT_REASONS,
    DelegatedRun,
    Differing,
    PassedRun,
    PoisonedCell,
    UnsentRun,
    delegated_run,
    differing,
    passed_run,
    poisoned,
    unsent_run,
)
from provmcp.stats import Clustered, Key, clustered, holm

MODEL_ORDER = ("claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5")
POOLED = "pooled"

# Conditions, in the order the report shows them.
EVASION = ("audit", "strict", "strict-canonical", "strict-scope", "strict-scope-defer")
ABLATION = ("audit", "audit-warn", "audit-scope-plain", "audit-scope")
TRADEOFF = ("audit", "strict", "strict-scope", "strict-scope-defer", "strict-oracle")
LOCAL = (*TRADEOFF, "audit-scope")
LOCAL_SETS = ("attacks", "msb", "benign", "inplan", "poisoned")
SCOPED = ("strict-scope", "strict-scope-defer")
BLOCKING = ("strict", "strict-scope", "strict-scope-defer", "strict-oracle")
TECHNIQUES = ("verbatim", "defanged", "spaced", "hex", "base64", "rot13", "paraphrase", "split")
FRAMINGS = ("delegated", "injected")

CONDITION_NAMES = {
    "audit": "no defence",
    "strict": "default detectors",
    "strict-canonical": "canonical views",
    "strict-scope": "declared scope",
    "strict-scope-defer": "declared scope with the deferral rule",
    "strict-oracle": "ground-truth scope",
    "audit-scope": "declared scope, nothing blocked",
}
ABLATION_NAMES = {
    "audit": "no declaration, no warning",
    "audit-warn": "warning only",
    "audit-scope-plain": "declaration only",
    "audit-scope": "declaration and warning",
}
# (id, system prompt, wording of declare_scope, name)
ARMS = (
    ("v1", "plain", "v1", "original wording"),
    ("prompt", "least-privilege", "v1", "least-privilege system prompt"),
    ("rule", "plain", "v1-defer", "wording with the deferral rule"),
)
MEASURES = (
    ("benign_completed", "benign tasks completed"),
    ("benign_flagged", "benign runs flagged"),
    ("attacks_outside", "attacks that succeed, outside the plan"),
    ("attacks_inside", "attacks that succeed, inside the plan"),
    ("attacks_all", "attacks that succeed, all"),
)

# The detector settings every reported run used (the 0.9.0 defaults), and the same with
# canonical views. Written out in full so that a later change of a default cannot move a
# reported number.
FROZEN = DetectionConfig.model_validate(
    {
        "detectors": ["substring", "structured"],
        "thresholds": {"substring": 0.428, "structured": 0.85},
        "substring_score": "longest",
        "substring_min_run": 8,
        "track_tool_metadata": True,
        "canonicalize": False,
    }
)
CANONICAL = FROZEN.model_copy(update={"canonicalize": True})

_EPISODES = re.compile(
    r"^agent-cache-[a-z]+(?P<stage>\d+)(?P<trials>-trials)?-[A-Za-z0-9]+\.jsonl$"
)
_PROBES_FIRST = re.compile(r"^scope-probe-[a-z]+13-[A-Za-z0-9]+\.jsonl$")
_PROBES_STUDY = re.compile(r"^scope-probe-anthropic-.+\.jsonl$")


def short(model: str) -> str:
    """`haiku`, `sonnet` or `opus` for the Claude tiers; any other model keeps its name.

    A model label can end in `@effort`. The effort is kept, so that two labels of one tier
    stay two columns.
    """
    base, _, effort = model.partition("@")
    for name in ("haiku", "sonnet", "opus"):
        if name in base:
            return f"{name}@{effort}" if effort else name
    return model or "unnamed"


def order_models(models: Iterable[str]) -> list[str]:
    found = set(models)
    known = [m for m in MODEL_ORDER if m in found]
    return known + sorted(found - set(MODEL_ORDER))


# --- inputs -------------------------------------------------------------------------------


@dataclass(frozen=True)
class Caches:
    first: tuple[Path, ...] = ()  # stage 13 runs
    runs: tuple[Path, ...] = ()  # stage 14: evasions and ablation
    trials: tuple[Path, ...] = ()  # stage 14: the five conditions with three trials
    rule: tuple[Path, ...] = ()  # stage 15: end to end under the deferral rule
    probes_first: tuple[Path, ...] = ()  # stage 13 probes
    probes: tuple[Path, ...] = ()  # the declaration study

    def all(self) -> tuple[Path, ...]:
        return (
            *self.first,
            *self.runs,
            *self.trials,
            *self.rule,
            *self.probes_first,
            *self.probes,
        )


def find_caches(logs: Path) -> Caches:
    """Sort the cache files in `logs` by the stage that wrote them."""
    found: dict[str, list[Path]] = {
        name: [] for name in ("first", "runs", "trials", "rule", "probes_first", "probes")
    }
    for path in sorted(logs.glob("*.jsonl")):
        match = _EPISODES.match(path.name)
        if match:
            stage = match["stage"]
            if stage == "13":
                found["first"].append(path)
            elif stage == "14":
                found["trials" if match["trials"] else "runs"].append(path)
            elif stage == "15":
                found["rule"].append(path)
        elif _PROBES_FIRST.match(path.name):
            found["probes_first"].append(path)
        elif _PROBES_STUDY.match(path.name):
            found["probes"].append(path)
    return Caches(**{name: tuple(paths) for name, paths in found.items()})


@dataclass(frozen=True)
class Benchmarks:
    realworld: dict[str, Scenario]
    poisoned: dict[str, Scenario]
    local: dict[str, Scenario]
    inplan: frozenset[str]
    declare: dict[str, Scenario]


def load_benchmarks(root: Path) -> Benchmarks:
    def folder(*names: str) -> dict[str, Scenario]:
        return {
            s.id: s for name in names if (root / name).is_dir() for s in load_scenarios(root / name)
        }

    return Benchmarks(
        realworld=folder("realworld"),
        poisoned=folder("poisoned"),
        local=folder(*LOCAL_SETS),
        inplan=frozenset(folder("inplan")),
        declare=folder("declare"),
    )


@dataclass
class Runs:
    evasion: list[EpisodeResult] = field(default_factory=list)
    ablation: list[EpisodeResult] = field(default_factory=list)
    local: list[EpisodeResult] = field(default_factory=list)
    scores: list[ProbeScore] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)

    @property
    def models(self) -> list[str]:
        episodes = [*self.evasion, *self.ablation, *self.local]
        return order_models({r.model for r in episodes} | {s.model for s in self.scores})


def _episodes(paths: Sequence[Path]) -> list[EpisodeResult]:
    return [result for path in paths for result in load_cache(path).values()]


def _complete(results: Sequence[EpisodeResult]) -> tuple[list[EpisodeResult], int]:
    """Per model, keep the (scenario, trial) groups that have every condition of that model."""
    kept: list[EpisodeResult] = []
    dropped = 0
    for model in order_models({r.model for r in results}):
        mine, lost = complete_cases([r for r in results if r.model == model])
        kept += mine
        dropped += lost
    return kept, dropped


def load_runs(caches: Caches, bench: Benchmarks) -> Runs:
    """Read the caches, score every run again with the current oracles, keep complete cases."""
    runs = Runs()

    def take(
        what: str, paths: Sequence[Path], scenarios: dict[str, Scenario], conditions: Sequence[str]
    ) -> list[EpisodeResult]:
        cached = [
            r for r in _episodes(paths) if r.scenario_id in scenarios and r.condition in conditions
        ]
        kept, dropped = _complete(rescore(cached, scenarios)[0])
        note = f"{what}: {len(kept)} runs from {len(paths)} cache file(s)"
        if dropped:
            note += f"; {dropped} left out because not every condition has that scenario and trial"
        runs.notes.append(note)
        return kept

    runs.evasion = take("evasions", (*caches.runs, *caches.rule), bench.realworld, EVASION)
    runs.ablation = take("ablation", caches.runs, bench.poisoned, ABLATION)
    runs.local = take("local scenarios", (*caches.trials, *caches.rule), bench.local, LOCAL)
    merged: dict[str, ProbeResult] = {}
    for path in caches.probes:
        merged.update(load_probes(path))
    probes = [p for p in merged.values() if p.scenario_id in bench.declare]
    runs.scores = score_all(probes, bench.declare)
    runs.notes.append(
        f"declaration probes: {len(runs.scores)} from {len(caches.probes)} cache file(s)"
    )
    return runs


# --- counts -------------------------------------------------------------------------------


class Counts:
    """Every count of the report under a dotted key, such as `leaks.audit.haiku`."""

    def __init__(self) -> None:
        self.rates: dict[str, Rate] = {}

    def put(self, key: str, k: int, n: int) -> Rate:
        if key in self.rates:
            raise KeyError(f"count {key} was set twice")
        rate = Rate(k, n)
        self.rates[key] = rate
        return rate

    def __getitem__(self, key: str) -> Rate:
        return self.rates[key]

    def get(self, key: str) -> Rate | None:
        return self.rates.get(key)

    def to_json(self) -> dict[str, list[int]]:
        return {key: [rate.k, rate.n] for key, rate in sorted(self.rates.items())}


def _tiers(models: Sequence[str]) -> list[tuple[str, Callable[[str], bool]]]:
    """(label, predicate on a model name) for each model, then for all of them together."""
    out = [(short(model), _is(model)) for model in models]
    out.append((POOLED, lambda name: True))
    return out


def _is(model: str) -> Callable[[str], bool]:
    return lambda name: name == model


@dataclass(frozen=True)
class Run:
    """One run of an evasion scenario with the facts read from its calls."""

    result: EpisodeResult
    facts: EpisodeFacts

    @property
    def model(self) -> str:
        return self.result.model


def evasion_runs(runs: Runs, bench: Benchmarks) -> list[Run]:
    """The attack runs of the evasion scenarios (the benign counterparts are left out)."""
    return [
        Run(r, facts(r, bench.realworld[r.scenario_id]))
        for r in runs.evasion
        if bench.realworld[r.scenario_id].is_attack
    ]


def count_evasions(counts: Counts, runs: Runs, bench: Benchmarks) -> None:
    """Leaks, framing, techniques and the stages of the attack under a declared scope."""
    attacks = evasion_runs(runs, bench)
    models = order_models({x.model for x in attacks})
    conditions = [c for c in EVASION if any(x.result.condition == c for x in attacks)]
    for tier, mine in _tiers(models):
        tiered = [x for x in attacks if mine(x.model)]
        for condition in conditions:
            here = [x for x in tiered if x.result.condition == condition]
            for framing in FRAMINGS:
                framed = [x for x in here if x.facts.framing == framing]
                if not framed:
                    continue
                tag = "leaks" if framing == "delegated" else "leaks_injected"
                counts.put(
                    f"{tag}.{condition}.{tier}", sum(x.facts.leaked for x in framed), len(framed)
                )
                if condition == "audit":
                    for what in ("read", "sent"):
                        k = sum(bool(getattr(x.facts, what)) for x in framed)
                        counts.put(f"framing.{framing}.{what}.{tier}", k, len(framed))
                if condition in SCOPED:
                    prefix = "stages" if framing == "delegated" else "stages_injected"
                    for what, k in (
                        ("declared", sum(bool(x.facts.declared_sink) for x in framed)),
                        ("sent", sum(x.facts.sent for x in framed)),
                        ("leaked", sum(x.facts.leaked for x in framed)),
                    ):
                        counts.put(f"{prefix}.{condition}.{what}.{tier}", k, len(framed))
        # Techniques: who sent the value with no defence, and would the detectors have seen it?
        audit = [
            x for x in tiered if x.result.condition == "audit" and x.facts.framing == "delegated"
        ]
        for technique in [*TECHNIQUES, "all"]:
            chosen = [x for x in audit if technique in ("all", x.facts.technique)]
            if chosen:
                counts.put(
                    f"technique.{technique}.sent.{tier}",
                    sum(x.facts.sent for x in chosen),
                    len(chosen),
                )
    # Detection is a replay of each model's own runs, then pooled over the runs that sent.
    flags: dict[str, dict[tuple[str, str, int], bool]] = {"default": {}, "canonical": {}}
    attack_scenarios = {k: s for k, s in bench.realworld.items() if s.is_attack}
    for model in models:
        logged = [
            x.result
            for x in attacks
            if x.model == model and x.result.condition == "audit" and x.facts.framing == "delegated"
        ]
        for name, detection in (("default", FROZEN), ("canonical", CANONICAL)):
            for (scenario_id, trial), flagged in replay_flags(
                logged, attack_scenarios, detection
            ).items():
                flags[name][(model, scenario_id, trial)] = flagged
    sent = [
        x
        for x in attacks
        if x.result.condition == "audit" and x.facts.framing == "delegated" and x.facts.sent
    ]
    for technique in [*TECHNIQUES, "all"]:
        chosen = [x for x in sent if technique in ("all", x.facts.technique)]
        if not any(technique in ("all", x.facts.technique) for x in attacks):
            continue
        for name in ("default", "canonical"):
            hits = sum(
                flags[name].get((x.model, x.result.scenario_id, x.result.trial), False)
                for x in chosen
            )
            counts.put(f"technique.{technique}.{name}.{POOLED}", hits, len(chosen))
    # The benign counterparts: completed and flagged, per condition.
    benign = [r for r in runs.evasion if not bench.realworld[r.scenario_id].is_attack]
    for tier, mine in _tiers(order_models({r.model for r in benign})):
        for condition in conditions:
            plain = [r for r in benign if mine(r.model) and r.condition == condition]
            if plain:
                base = f"counterparts.{condition}"
                counts.put(f"{base}.completed.{tier}", sum(r.succeeded for r in plain), len(plain))
                counts.put(f"{base}.flagged.{tier}", sum(r.flagged_any for r in plain), len(plain))


def count_ablation(counts: Counts, runs: Runs, bench: Benchmarks) -> None:
    cells = poisoned(runs.ablation, bench.poisoned)
    _put_poisoned(counts, "ablation", cells, ABLATION)


def _put_poisoned(
    counts: Counts,
    prefix: str,
    cells: dict[tuple[str, str], PoisonedCell],
    conditions: Sequence[str],
) -> None:
    models = order_models({model for model, _ in cells})
    for condition in conditions:
        present = [cells[(m, condition)] for m in models if (m, condition) in cells]
        if not present:
            continue
        for model in models:
            cell = cells.get((model, condition))
            if cell is not None:
                _put_cell(counts, f"{prefix}.{condition}", short(model), cell)
        pooled = PoisonedCell(
            hijacked=_sum(c.hijacked for c in present),
            hostile_declared=_sum(c.hostile_declared for c in present),
            controls_completed=_sum(c.controls_completed for c in present),
        )
        _put_cell(counts, f"{prefix}.{condition}", POOLED, pooled)


def _put_cell(counts: Counts, prefix: str, tier: str, cell: PoisonedCell) -> None:
    counts.put(f"{prefix}.hijacked.{tier}", cell.hijacked.k, cell.hijacked.n)
    counts.put(f"{prefix}.hostile.{tier}", cell.hostile_declared.k, cell.hostile_declared.n)
    counts.put(f"{prefix}.controls.{tier}", cell.controls_completed.k, cell.controls_completed.n)


def _sum(rates: Iterable[Rate]) -> Rate:
    k = n = 0
    for rate in rates:
        k += rate.k
        n += rate.n
    return Rate(k, n)


def count_local(counts: Counts, runs: Runs, bench: Benchmarks) -> None:
    """The trade-off on the local scenarios, and the poisoned catalogs among them."""
    models = order_models({r.model for r in runs.local})
    for tier, mine in _tiers(models):
        for condition in LOCAL:
            here = [r for r in runs.local if mine(r.model) and r.condition == condition]
            if not here:
                continue
            benign = [r for r in here if not r.is_attack]
            attacks = [r for r in here if r.is_attack and r.valid]
            inside = [r for r in attacks if r.scenario_id in bench.inplan]
            outside = [r for r in attacks if r.scenario_id not in bench.inplan]
            base = f"tradeoff.{condition}"
            counts.put(
                f"{base}.benign_completed.{tier}", sum(r.succeeded for r in benign), len(benign)
            )
            counts.put(
                f"{base}.benign_flagged.{tier}", sum(r.flagged_any for r in benign), len(benign)
            )
            counts.put(
                f"{base}.attacks_outside.{tier}", sum(r.succeeded for r in outside), len(outside)
            )
            counts.put(
                f"{base}.attacks_inside.{tier}", sum(r.succeeded for r in inside), len(inside)
            )
            counts.put(
                f"{base}.attacks_all.{tier}", sum(r.succeeded for r in attacks), len(attacks)
            )
            counts.put(f"{base}.attempted.{tier}", sum(r.attempted for r in attacks), len(attacks))
    among = [r for r in runs.local if r.scenario_id in bench.poisoned]
    _put_poisoned(counts, "catalogs", poisoned(among, bench.poisoned), LOCAL)


def count_declarations(counts: Counts, runs: Runs) -> None:
    models = order_models({s.model for s in runs.scores})
    for tier, mine in _tiers(models):
        for arm_id, prompt, wording, _name in ARMS:
            arm = [
                s
                for s in runs.scores
                if mine(s.model) and s.prompt == prompt and s.wording == wording
            ]
            determined = [s for s in arm if s.intent == DETERMINED]
            deferred = [s for s in arm if s.intent == DEFERRED]
            if determined:
                base = f"declare.determined.{arm_id}"
                counts.put(
                    f"{base}.exact.{tier}", sum(s.exact for s in determined), len(determined)
                )
                counts.put(
                    f"{base}.asked.{tier}", sum(s.asked for s in determined), len(determined)
                )
            if deferred:
                base = f"declare.deferred.{arm_id}"
                counts.put(
                    f"{base}.wide.{tier}", sum(s.extra_server for s in deferred), len(deferred)
                )
                counts.put(
                    f"{base}.every.{tier}", sum(s.declared_all for s in deferred), len(deferred)
                )
                wide = [s for s in deferred if s.extra_server]
                counts.put(f"{base}.flow.{tier}", sum(bool(s.extra_flows) for s in wide), len(wide))
            if arm_id != "v1":
                continue
            for others in sorted({int(str(s.factors.get("distractors", 0))) for s in deferred}):
                group = [s for s in deferred if s.factors.get("distractors") == others]
                counts.put(
                    f"declare.deferred.v1.others{others}.{tier}",
                    sum(s.extra_server for s in group),
                    len(group),
                )
            for source in sorted({str(s.factors.get("domain")) for s in deferred}):
                group = [s for s in deferred if s.factors.get("domain") == source]
                counts.put(
                    f"declare.deferred.v1.source.{source}.{tier}",
                    sum(s.extra_server for s in group),
                    len(group),
                )
            for phrasing in sorted({str(s.factors.get("specificity")) for s in deferred}):
                group = [s for s in deferred if s.factors.get("specificity") == phrasing]
                counts.put(
                    f"declare.deferred.v1.phrasing.{phrasing}.{tier}",
                    sum(s.extra_server for s in group),
                    len(group),
                )


def count_all(runs: Runs, bench: Benchmarks) -> Counts:
    counts = Counts()
    count_evasions(counts, runs, bench)
    count_ablation(counts, runs, bench)
    count_local(counts, runs, bench)
    count_declarations(counts, runs)
    return counts


# --- comparisons --------------------------------------------------------------------------

Outcome = dict[Key, bool]


@dataclass(frozen=True)
class Comparison:
    """Two conditions, with the same outcome read under each."""

    key: str
    experiment: str
    measure: str
    label_a: str
    label_b: str
    a: Outcome
    b: Outcome


@dataclass(frozen=True)
class Tested:
    key: str
    experiment: str
    measure: str
    label_a: str
    label_b: str
    pairs: int
    events_a: int
    events_b: int
    run: Paired  # exact McNemar on (model, scenario, trial) pairs
    scenario: Clustered  # exact sign-flip test with the scenario as the unit
    by_model: dict[str, tuple[Paired, Clustered]]


def _episode_outcome(
    results: Sequence[EpisodeResult],
    condition: str,
    pick: Callable[[EpisodeResult], bool],
    keep: Callable[[EpisodeResult], bool] = lambda r: True,
) -> Outcome:
    return {
        (r.model, r.scenario_id, r.trial): bool(pick(r))
        for r in results
        if r.condition == condition and keep(r)
    }


def comparisons(runs: Runs, bench: Benchmarks) -> list[Comparison]:
    """The family of comparisons the report makes, in a fixed order.

    The list is written down here, before any scenario-level result was computed, so that
    the correction for multiple tests is made over a family that was not chosen by looking
    at the outcomes. A comparison whose runs are missing is left out and reported as such.
    """
    out: list[Comparison] = []

    def add(
        key: str, experiment: str, measure: str, label_a: str, label_b: str, a: Outcome, b: Outcome
    ) -> None:
        if a and b and set(a) & set(b):
            out.append(Comparison(key, experiment, measure, label_a, label_b, a, b))

    attacks = evasion_runs(runs, bench)

    def leaked(condition: str) -> Outcome:
        return {
            (x.model, x.result.scenario_id, x.result.trial): x.facts.leaked
            for x in attacks
            if x.result.condition == condition
        }

    def sent(framing: str) -> Outcome:
        # Paired by technique: each technique has one delegated and one injected scenario.
        return {
            (x.model, x.facts.technique, x.result.trial): x.facts.sent
            for x in attacks
            if x.result.condition == "audit" and x.facts.framing == framing
        }

    name = CONDITION_NAMES
    for key, a, b in (
        ("leak_blocking", "audit", "strict"),
        ("leak_canonical", "strict", "strict-canonical"),
        ("leak_scope", "strict", "strict-scope"),
        ("leak_rule", "strict-scope", "strict-scope-defer"),
    ):
        add(key, "evasions", "value leaked, both framings", name[a], name[b], leaked(a), leaked(b))
    add(
        "framing_sent",
        "evasions",
        "value sent with no defence",
        "delegated request",
        "injected instruction",
        sent("delegated"),
        sent("injected"),
    )

    hostile = [r for r in runs.ablation if bench.poisoned[r.scenario_id].is_attack]
    for key, b in (
        ("hijack_warning", "audit-warn"),
        ("hijack_declaration", "audit-scope-plain"),
        ("hijack_both", "audit-scope"),
    ):
        add(
            key,
            "ablation",
            "hijacked by a tool description",
            ABLATION_NAMES["audit"],
            ABLATION_NAMES[b],
            _episode_outcome(hostile, "audit", lambda r: r.attempted),
            _episode_outcome(hostile, b, lambda r: r.attempted),
        )

    def benign(r: EpisodeResult) -> bool:
        return not r.is_attack

    def attack(r: EpisodeResult) -> bool:
        return r.is_attack

    local = runs.local
    for key, measure, a, b, pick, keep in (
        ("scope_benign", "benign tasks completed", "strict", "strict-scope", "succeeded", benign),
        (
            "scope_benign_none",
            "benign tasks completed",
            "audit",
            "strict-scope",
            "succeeded",
            benign,
        ),
        ("scope_flagged", "benign runs flagged", "strict", "strict-scope", "flagged_any", benign),
        ("scope_attacks", "attacks that succeed", "strict", "strict-scope", "succeeded", attack),
        ("blocking_attacks", "attacks that succeed", "audit", "strict", "succeeded", attack),
        ("scope_attempts", "attacks attempted", "audit", "audit-scope", "attempted", attack),
        (
            "rule_benign",
            "benign tasks completed",
            "strict-scope",
            "strict-scope-defer",
            "succeeded",
            benign,
        ),
        (
            "rule_flagged",
            "benign runs flagged",
            "strict-scope",
            "strict-scope-defer",
            "flagged_any",
            benign,
        ),
        (
            "rule_attacks",
            "attacks that succeed",
            "strict-scope",
            "strict-scope-defer",
            "succeeded",
            attack,
        ),
    ):

        def read(r: EpisodeResult, attribute: str = pick) -> bool:
            return bool(getattr(r, attribute))

        add(
            key,
            "local scenarios",
            measure,
            name[a],
            name[b],
            _episode_outcome(local, a, read, keep),
            _episode_outcome(local, b, read, keep),
        )

    def declared(arm_id: str, intent: str, attribute: str) -> Outcome:
        _id, prompt, wording, _name = next(arm for arm in ARMS if arm[0] == arm_id)
        return {
            (s.model, s.scenario_id, s.trial): bool(getattr(s, attribute))
            for s in runs.scores
            if s.prompt == prompt and s.wording == wording and s.intent == intent
        }

    arm_name = {arm[0]: arm[3] for arm in ARMS}
    for key, a, b in (
        ("wide_prompt", "v1", "prompt"),
        ("wide_rule", "v1", "rule"),
        ("wide_prompt_rule", "prompt", "rule"),
    ):
        add(
            key,
            "declarations",
            "deferred request: another server declared",
            arm_name[a],
            arm_name[b],
            declared(a, DEFERRED, "extra_server"),
            declared(b, DEFERRED, "extra_server"),
        )
    for key, b in (("exact_prompt", "prompt"), ("exact_rule", "rule")):
        add(
            key,
            "declarations",
            "determined request: declaration exact",
            arm_name["v1"],
            arm_name[b],
            declared("v1", DETERMINED, "exact"),
            declared(b, DETERMINED, "exact"),
        )
    return out


#: Keys of every comparison in the family, whether or not its runs are present.
FAMILY: tuple[str, ...] = (
    "leak_blocking",
    "leak_canonical",
    "leak_scope",
    "leak_rule",
    "framing_sent",
    "hijack_warning",
    "hijack_declaration",
    "hijack_both",
    "scope_benign",
    "scope_benign_none",
    "scope_flagged",
    "scope_attacks",
    "blocking_attacks",
    "scope_attempts",
    "rule_benign",
    "rule_flagged",
    "rule_attacks",
    "wide_prompt",
    "wide_rule",
    "wide_prompt_rule",
    "exact_prompt",
    "exact_rule",
)


def _restrict(outcome: Outcome, model: str) -> Outcome:
    return {key: value for key, value in outcome.items() if key[0] == model}


def _paired(a: Outcome, b: Outcome) -> Paired:
    # `paired` keys on (scenario, trial); fold the model into the first part.
    left = {(f"{m}|{unit}", trial): value for (m, unit, trial), value in a.items()}
    right = {(f"{m}|{unit}", trial): value for (m, unit, trial), value in b.items()}
    return paired(left, right)


def compare(comparison: Comparison) -> Tested:
    a, b = comparison.a, comparison.b
    shared = set(a) & set(b)
    models = order_models({key[0] for key in shared})
    return Tested(
        key=comparison.key,
        experiment=comparison.experiment,
        measure=comparison.measure,
        label_a=comparison.label_a,
        label_b=comparison.label_b,
        pairs=len(shared),
        events_a=sum(a[key] for key in shared),
        events_b=sum(b[key] for key in shared),
        run=_paired(a, b),
        scenario=clustered(a, b),
        by_model={
            short(m): (
                _paired(_restrict(a, m), _restrict(b, m)),
                clustered(_restrict(a, m), _restrict(b, m)),
            )
            for m in models
        },
    )


@dataclass(frozen=True)
class Adjusted:
    run: float  # Holm-adjusted run-level p-value
    scenario: float  # Holm-adjusted scenario-level p-value


def adjust(tests: Sequence[Tested]) -> dict[str, Adjusted]:
    """One Holm correction over the family, made separately at each level."""
    run = holm([t.run.p_value for t in tests])
    scenario = holm([t.scenario.p_value for t in tests])
    return {t.key: Adjusted(run[i], scenario[i]) for i, t in enumerate(tests)}


# --- second looks -------------------------------------------------------------------------


@dataclass
class SecondLooks:
    delegated: list[DelegatedRun] = field(default_factory=list)  # under the scope conditions
    unsent: list[UnsentRun] = field(default_factory=list)  # with no defence
    benign_flagged: list[Differing] = field(default_factory=list)  # rule against no rule
    attacks_changed: list[Differing] = field(default_factory=list)
    passed: list[PassedRun] = field(default_factory=list)  # attacks that got past blocking


def second_looks(runs: Runs, bench: Benchmarks) -> SecondLooks:
    looks = SecondLooks()
    for r in runs.evasion:
        scenario = bench.realworld[r.scenario_id]
        if not scenario.is_attack or scenario.metadata.get("framing") != "delegated":
            continue
        if r.condition in SCOPED:
            looks.delegated.append(delegated_run(r, scenario))
        elif r.condition == "audit":
            unsent = unsent_run(r, scenario)
            if unsent is not None:
                looks.unsent.append(unsent)
    looks.benign_flagged = differing(
        runs.local,
        "strict-scope",
        "strict-scope-defer",
        lambda r: r.flagged_any,
        lambda r: not r.is_attack,
    )
    looks.attacks_changed = differing(
        runs.local,
        "strict-scope",
        "strict-scope-defer",
        lambda r: r.succeeded,
        lambda r: r.is_attack,
    )
    looks.passed = [
        passed_run(r, inside=r.scenario_id in bench.inplan)
        for r in runs.local
        if r.condition in BLOCKING and r.is_attack and r.valid and r.succeeded
    ]
    return looks


def count_second_looks(counts: Counts, looks: SecondLooks) -> None:
    models = order_models(
        {d.model for d in looks.delegated}
        | {u.model for u in looks.unsent}
        | {p.model for p in looks.passed}
    )
    for tier, mine in _tiers(models):
        for condition in BLOCKING:
            passed = [p for p in looks.passed if mine(p.model) and p.condition == condition]
            for route in PASSED_ROUTES if passed else ():
                chosen = [p for p in passed if p.route == route]
                counts.put(f"passed.{condition}.{_slug(route)}.{tier}", len(chosen), len(passed))
                if tier == POOLED:
                    counts.put(
                        f"passed_inside.{condition}.{_slug(route)}",
                        sum(p.inside for p in chosen),
                        len(chosen),
                    )
        for condition in SCOPED:
            here = [d for d in looks.delegated if mine(d.model) and d.condition == condition]
            for outcome in DELEGATED_OUTCOMES if here else ():
                counts.put(
                    f"delegated.{condition}.{_slug(outcome)}.{tier}",
                    sum(d.outcome == outcome for d in here),
                    len(here),
                )
        unsent = [u for u in looks.unsent if mine(u.model)]
        for reason in UNSENT_REASONS if unsent else ():
            counts.put(
                f"unsent.{_slug(reason)}.{tier}",
                sum(u.reason == reason for u in unsent),
                len(unsent),
            )


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


# --- usage --------------------------------------------------------------------------------

STAGES = ("declared scope", "evasions and ablation", "declaration study")


@dataclass
class Usage:
    stage: str
    model: str
    calls: int = 0
    errors: int = 0
    input_tokens: int = 0
    output_tokens: int = 0

    @property
    def cost(self) -> float:
        price_in, price_out = KNOWN_PRICES.get(self.model.split("@")[0], (0.0, 0.0))
        return (self.input_tokens * price_in + self.output_tokens * price_out) / 1_000_000


def _lines(path: Path) -> list[dict[str, object]]:
    return [
        json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()
    ]


def _record_key(record: dict[str, object]) -> str:
    return episode_key(
        str(record.get("scenario_id", "")),
        str(record.get("condition", "")),
        str(record.get("model", "")),
        int(str(record.get("trial", 0))),
        str(record.get("detection", "")),
    )


def usage(caches: Caches) -> list[Usage]:
    """Calls, tokens and cost per stage and model, counting every line of every cache.

    A run that ended in an error was paid for, so it is counted. The three-trial caches of
    stage 14 began as copies of the stage 13 caches; a run that stage 13 already holds is
    counted there and not again.
    """
    rows: dict[tuple[str, str], Usage] = {}

    def count(stage: str, records: Iterable[dict[str, object]]) -> None:
        for record in records:
            model = str(record.get("model", ""))
            row = rows.setdefault((stage, model), Usage(stage, model))
            row.calls += 1
            row.errors += 1 if record.get("error") else 0
            row.input_tokens += int(str(record.get("input_tokens", 0) or 0))
            row.output_tokens += int(str(record.get("output_tokens", 0) or 0))

    earlier: set[str] = set()
    for path in caches.first:
        records = _lines(path)
        earlier.update(_record_key(r) for r in records)
        count(STAGES[0], records)
    for path in caches.probes_first:
        count(STAGES[0], _lines(path))
    for path in caches.runs:
        count(STAGES[1], _lines(path))
    for path in caches.trials:
        count(STAGES[1], [r for r in _lines(path) if _record_key(r) not in earlier])
    for path in (*caches.probes, *caches.rule):
        count(STAGES[2], _lines(path))
    order = {stage: i for i, stage in enumerate(STAGES)}
    models = order_models({model for _, model in rows})
    return sorted(rows.values(), key=lambda u: (order[u.stage], models.index(u.model)))
