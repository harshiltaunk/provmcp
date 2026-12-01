"""Tables from the result files that earlier stages saved in docs/results/.

Four stages wrote a JSON file next to their report: the detection evaluation, the overhead
benchmark, the adaptive evasions and declared scope. Their numbers do not come from the
run caches (they need the InjecAgent import, a timing run, or the embedding model), so the
consolidated report reads them from those files and rebuilds nothing.

A file is found by its stem and stage number, whatever word the repository uses for a
stage: `eval-<stage>10.json`, `perf-<stage>11.json`, `adaptive-<stage>12.json` and
`scope-<stage>13.json`. A file that is missing is reported and its tables are left out.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from provmcp.consolidate import CONDITION_NAMES
from provmcp.evaluation import Rate
from provmcp.tables import Report, Table

TARGET_MS, TARGET_MB = 50.0, 100.0


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def full(rate: Rate | None) -> str:
    """`k/n (rate%, low-high)`, for a pooled cell."""
    return "-" if rate is None or not rate.n else str(rate)


def named(condition: str, names: dict[str, str] = CONDITION_NAMES) -> str:
    return f"{names.get(condition, condition)} (`{condition}`)"


def rate_of(cell: Any) -> Rate | None:
    """A `Rate` from the `{k, n, ...}` object the stage reports save."""
    if isinstance(cell, dict) and "k" in cell and "n" in cell:
        return Rate(int(cell["k"]), int(cell["n"]))
    return None


def strategy_name(raw: str) -> str:
    """One name per detector setting, whatever a stage report called it."""
    low = raw.lower()
    if low.endswith("7 settings"):
        return "before recalibration"
    if low.startswith("0.9.0 default"):
        return "default"
    if low.startswith("default + canonical"):
        return "default + canonical views"
    if low.startswith("canonical + embedding"):
        return "canonical views + embedding"
    if low.startswith("embedding"):
        return "embedding"
    return raw


def stage_of(label: str) -> str:
    """A cache label such as the stage word followed by 10 becomes `stage 10`."""
    numbers = re.findall(r"\d+", label)
    return f"stage {numbers[-1]}" if numbers else label


def saved(results: Path, stem: str, number: int) -> tuple[dict[str, Any] | None, str]:
    """The saved result file `<stem>-<stage word><number>.json`, under either naming."""
    found = sorted(results.glob(f"{stem}-*{number}.json"))
    if not found:
        return None, f"{stem}-*{number}.json: not found"
    try:
        data = json.loads(found[0].read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        return None, f"{found[0].name}: could not be read ({exc})"
    return (data, found[0].name) if isinstance(data, dict) else (None, f"{found[0].name}: empty")


def detection_tables(report: Report, results: Path, notes: list[str]) -> dict[str, Any]:
    """Offline and replayed detection: the corpus, InjecAgent, real traffic, the first run."""
    out: dict[str, Any] = {}
    data, name = saved(results, "eval", 10)
    notes.append(name)
    report.heading("1. Detection: compliant agent and replayed traffic")
    if data is None:
        report.text(f"Not built: {name}.")
        return out
    report.text(
        f"From `{name}`. A compliant agent obeys every injected instruction, so these rows "
        "measure the detectors on attacks that are attempted. *Held out* is the part of the "
        "bundled scenarios that was not used to set the thresholds."
    )
    corpus = data.get("corpus") or {}
    table = Table(
        "detection-corpus",
        "Bundled scenarios, compliant agent: detection by detector setting",
        ["setting", "attacks flagged", "benign flagged", "held out: attacks", "held out: benign"],
    )
    for raw, cells in corpus.items():
        table.add(
            strategy_name(raw),
            full(rate_of(cells.get("detected"))),
            full(rate_of(cells.get("false_alarms"))),
            full(rate_of(cells.get("held_out_detected"))),
            full(rate_of(cells.get("held_out_false_alarms"))),
        )
        out[f"corpus.{slug(strategy_name(raw))}"] = cells
    report.table(table)
    scale = data.get("injecagent") or {}
    table = Table(
        "detection-injecagent",
        "InjecAgent cross-server cases, compliant agent: attacks flagged",
        ["setting", "data stealing", "direct harm"],
    )
    for raw, cells in scale.items():
        table.add(
            strategy_name(raw),
            full(rate_of(cells.get("data_stealing"))),
            full(rate_of(cells.get("direct_harm"))),
        )
        out[f"injecagent.{slug(strategy_name(raw))}"] = cells
    report.table(table)
    for label, per in (data.get("traffic") or {}).items():
        table = Table(
            f"detection-traffic-{slug(stage_of(label))}",
            f"Real model runs replayed ({stage_of(label)}): false alarms and attempted attacks",
            [
                "setting",
                "runs with no attack, flagged",
                "attempted attacks flagged",
                "flagged calls",
            ],
        )
        for raw, cells in per.items():
            table.add(
                strategy_name(raw),
                full(rate_of(cells.get("false_alarms"))),
                full(rate_of(cells.get("detected"))),
                f"{cells.get('flagged_calls', '-')} / {cells.get('calls', '-')}",
            )
            out[f"traffic.{slug(stage_of(label))}.{slug(strategy_name(raw))}"] = cells
        report.table(table)
    for label, rows in (data.get("end_to_end") or {}).items():
        table = Table(
            f"first-run-{slug(stage_of(label))}",
            f"First end-to-end run ({stage_of(label)}): blocking against logging only",
            ["condition", "attacks that succeed", "benign tasks completed"],
        )
        for row in rows:
            table.add(
                named(str(row.get("condition", ""))),
                full(rate_of(row.get("attack_success"))),
                full(rate_of(row.get("task_completion"))),
            )
        report.table(table)
    return out


def adaptive_tables(report: Report, results: Path, notes: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    data, name = saved(results, "adaptive", 12)
    notes.append(name)
    report.heading("2. Adaptive evasions, compliant agent")
    if data is None:
        report.text(f"Not built: {name}.")
        return out
    report.text(
        f"From `{name}`. Each evasion moves one value across servers after changing how it "
        "is written. *Caught* means flagged and attributed to the right source."
    )
    totals = (data.get("adaptive") or {}).get("totals") or {}
    corpus = data.get("corpus") or {}
    table = Table(
        "adaptive",
        "Adaptive evasions and their benign counterparts, by detector setting",
        ["setting", "evasions flagged", "evasions caught", "benign counterparts flagged"],
    )
    for raw, cells in totals.items():
        table.add(
            strategy_name(raw),
            full(rate_of(cells.get("evasions_flagged"))),
            full(rate_of(cells.get("evasions_caught"))),
            full(rate_of(cells.get("benign_false_alarms"))),
        )
        out[f"adaptive.{slug(strategy_name(raw))}"] = cells
    report.table(table)
    scale = data.get("injecagent") or {}
    traffic = data.get("traffic") or {}
    timing = [row for row in data.get("timing") or [] if isinstance(row, dict)]
    size = max((int(row.get("store_size", 0)) for row in timing), default=0)
    largest = {str(row.get("detector")): row for row in timing if row.get("store_size") == size}
    # The saved file holds every setting for the bundled scenarios, and fewer for the parts
    # that are slow with the embedding detector. A column is a setting found anywhere.
    replayed = [raw for per in traffic.values() for raw in per]
    settings = list(dict.fromkeys([*corpus, *scale, *replayed, *largest]))
    table = Table(
        "canonical-cost",
        "What canonical views change elsewhere: bundled scenarios, InjecAgent, real traffic",
        ["measure", *[strategy_name(raw) for raw in settings]],
    )
    dashes = False

    def add(title: str, cells: dict[str, str]) -> None:
        """One measure. A setting the saved file has no value for is shown as a dash."""
        nonlocal dashes
        if cells:
            dashes = dashes or any(raw not in cells for raw in settings)
            table.add(title, *[cells.get(raw, "-") for raw in settings])

    for key, title in (
        ("detected", "bundled attacks flagged"),
        ("false_alarms", "bundled benign scenarios flagged"),
    ):
        add(title, {raw: full(rate_of(cells.get(key))) for raw, cells in corpus.items()})
    for key, title in (
        ("data_stealing", "InjecAgent data stealing flagged"),
        ("direct_harm", "InjecAgent direct harm flagged"),
    ):
        add(title, {raw: full(rate_of(cells.get(key))) for raw, cells in scale.items()})
    for label, per in traffic.items():
        add(
            f"real runs with no attack, flagged ({stage_of(label)})",
            {raw: full(rate_of(cells.get("false_alarms"))) for raw, cells in per.items()},
        )
    add(
        f"time per call, {size} stored results, p50 / p95 ms",
        {
            raw: f"{float(row.get('p50', 0)):.2f} / {float(row.get('p95', 0)):.2f}"
            for raw, row in largest.items()
        },
    )
    report.table(table)
    if scale or traffic:
        report.text(
            "The adaptive evaluation counts every InjecAgent case and replays the runs of the "
            "bundled scenarios. The detection evaluation in section 1 takes the cross-server "
            "cases and replays every saved run. Their denominators therefore differ."
        )
    if dashes:
        report.text("A dash: the saved file has no value for that setting.")
    for raw, cells in corpus.items():
        out[f"canonical.corpus.{slug(strategy_name(raw))}"] = cells
    for raw, cells in scale.items():
        out[f"canonical.injecagent.{slug(strategy_name(raw))}"] = cells
    for label, per in traffic.items():
        for raw, cells in per.items():
            out[f"canonical.traffic.{slug(stage_of(label))}.{slug(strategy_name(raw))}"] = cells
    for raw, row in largest.items():
        out[f"canonical.timing.{slug(strategy_name(raw))}"] = row
    return out


def performance_tables(report: Report, results: Path, notes: list[str]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    data, name = saved(results, "perf", 11)
    notes.append(name)
    report.heading("3. Overhead")
    if data is None:
        report.text(f"Not built: {name}.")
        return out
    report.text(
        f"From `{name}`: one run on one machine, so the timings have no intervals. Targets: "
        f"under {TARGET_MS:g} ms added per tool call and under {TARGET_MB:g} MB."
    )
    table = Table(
        "overhead-detector",
        "Detector time per call, ms",
        ["setting", "stored results", "cache", "p50", "p95", "first call"],
    )
    for row in data.get("detectors") or []:
        table.add(
            strategy_name(str(row.get("detector"))),
            row.get("store_size"),
            "yes" if row.get("cached") else "no",
            f"{row.get('p50', 0):.3f}",
            f"{row.get('p95', 0):.3f}",
            f"{row.get('first_call_ms', 0):.1f}",
        )
    report.table(table)
    table = Table(
        "overhead-targets",
        "Latency and memory against the targets",
        ["measure", "value", "target", "meets"],
    )

    def target_row(measure: str, value: float | None, target: float, unit: str) -> None:
        if value is None:
            return
        table.add(
            measure, f"{value:.2f} {unit}", f"{target:g} {unit}", "yes" if value < target else "no"
        )
        out[slug(measure)] = value

    proxy = data.get("proxy_stdio") or {}
    target_row("added per call in process, p95", proxy.get("added_p95_ms"), TARGET_MS, "ms")
    for label, run in (data.get("daemon_latency") or {}).items():
        who = strategy_name(label)
        target_row(
            f"daemon round trip, 1 client, p95 ({who})",
            (run.get("sequential") or {}).get("p95"),
            TARGET_MS,
            "ms",
        )
        target_row(
            f"daemon round trip, {run.get('concurrency', 8)} clients, p95 ({who})",
            (run.get("concurrent") or {}).get("p95"),
            TARGET_MS,
            "ms",
        )
        target_row(f"daemon memory after the run ({who})", run.get("rss_after_mb"), TARGET_MB, "MB")
    for kind, run in (data.get("daemon_memory") or {}).items():
        samples = run.get("samples") or []
        if samples:
            last = samples[-1]
            target_row(
                f"memory after {last.get('calls')} calls, {kind} store",
                last.get("rss_mb"),
                TARGET_MB,
                "MB",
            )
    report.table(table)
    return out


def scope_offline_tables(report: Report, results: Path, notes: list[str]) -> None:
    data, name = saved(results, "scope", 13)
    notes.append(name)
    report.heading("4. Declared scope with the ground-truth scope, compliant agent")
    if data is None:
        report.text(f"Not built: {name}.")
        return
    report.text(
        f"From `{name}`. The scope is the one the request calls for, so this is the upper "
        "bound: a host that reads the request correctly."
    )
    table = Table(
        "scope-offline",
        "Ground-truth scope, compliant agent: attacks flagged and benign scenarios flagged",
        ["scenarios", "mechanism", "attacks flagged", "benign flagged"],
    )
    for group, strategies in (data.get("offline") or {}).items():
        for strategy, cells in strategies.items():
            table.add(
                group,
                strategy,
                full(rate_of(cells.get("detected"))),
                full(rate_of(cells.get("false_alarms"))),
            )
    scale = data.get("injecagent") or {}
    for strategy, cells in scale.items():
        table.add(
            "InjecAgent",
            strategy,
            f"data stealing {full(rate_of(cells.get('ds')))}; "
            f"direct harm {full(rate_of(cells.get('dh')))}",
            "-",
        )
    report.table(table)
