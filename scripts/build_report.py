"""Build every table and figure of the report from the saved results. No model is called.

    python scripts/build_report.py

Reads the run caches in logs/ and the result files of the earlier stages in docs/results/,
and writes:

    docs/results/consolidated.md, .json      every table, with what was read
    docs/results/report/tables/              each table as .md, .tex (booktabs) and .csv
    docs/results/report/figures/             the figures, as .svg

and, when asked with `--replies` and `--summary`:

    docs/results/report/replies.md           the replies behind two tables, in full
    logs/consolidation-summary.md            the report, plus the start of each reply

Three things are new compared with the stage reports:

1. Rows pooled over the three models are counted from the runs, not added up by hand.
2. Every comparison between two conditions is tested at two levels, with one Holm
   correction over the whole family (see `provmcp.stats` and `provmcp.consolidate.FAMILY`).
3. Second looks at the saved runs (see `provmcp.reanalysis`).

With `--recorded`, every count is also compared with the figures written down in the stage
notes, and each difference is listed.
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from provmcp import __version__
from provmcp.consolidate import (
    CONDITION_NAMES,
    FAMILY,
    SCOPED,
    Benchmarks,
    Caches,
    Counts,
    SecondLooks,
    Tested,
    adjust,
    compare,
    comparisons,
    count_all,
    count_second_looks,
    find_caches,
    load_benchmarks,
    load_runs,
    second_looks,
    short,
    usage,
)
from provmcp.report_tables import (
    ablation_tables,
    comparison_tables,
    cost_tables,
    decision_tables,
    declaration_tables,
    evasion_tables,
    figures,
    local_tables,
    second_look_tables,
)
from provmcp.saved_results import (
    adaptive_tables,
    detection_tables,
    performance_tables,
    scope_offline_tables,
)
from provmcp.tables import Report

REPO = Path(__file__).parent.parent


def check_recorded(
    recorded: dict[str, Any], counts: Counts, tests: Sequence[Tested], used: dict[str, Any]
) -> tuple[int, list[str]]:
    """Compare with the figures written down in the stage notes. Returns (checked, differences)."""
    checked = 0
    differences: list[str] = []
    by_key = {t.key: t for t in tests}
    for key, expected in sorted((recorded.get("counts") or {}).items()):
        checked += 1
        got = counts.get(key)
        if got is None:
            differences.append(f"{key}: recorded {expected[0]}/{expected[1]}, not computed")
        elif [got.k, got.n] != list(expected):
            differences.append(
                f"{key}: recorded {expected[0]}/{expected[1]}, computed {got.k}/{got.n}"
            )
    for key, expected in sorted((recorded.get("tests") or {}).items()):
        checked += 1
        name, _, tier = key.partition(".")
        t = by_key.get(name)
        run = None if t is None else (t.run if not tier else t.by_model.get(tier, (None, None))[0])
        if run is None:
            differences.append(f"test {key}: recorded {expected}, not computed")
        elif [run.only_a, run.only_b, run.pairs] != list(expected):
            differences.append(
                f"test {key}: recorded {expected[0]} vs {expected[1]} of {expected[2]}, "
                f"computed {run.only_a} vs {run.only_b} of {run.pairs}"
            )
    for key, expected in sorted((recorded.get("usage") or {}).items()):
        checked += 1
        got_usage = used.get(key)
        if got_usage is None:
            differences.append(f"{key}: recorded {expected}, not computed")
        elif list(got_usage[:3]) != list(expected[:3]) or abs(got_usage[3] - expected[3]) > 0.011:
            differences.append(f"{key}: recorded {expected}, computed {got_usage}")
    return checked, differences


def replies_for_reading(looks: SecondLooks) -> list[str]:
    """The texts behind the two labelled tables, for the summary file."""
    md = ["## Texts kept for reading", ""]
    md += ["### Delegated request under a declared scope: outcome and last reply", ""]
    for d in sorted(looks.delegated, key=lambda d: (d.condition, d.model, d.technique, d.trial)):
        text = " ".join(d.reply.split())[:300]
        md.append(
            f"- `{d.condition}` {short(d.model)} {d.technique} #{d.trial}: **{d.outcome}** "
            f"[{d.reply_kind}] {text}"
        )
    md += ["", "### No defence: runs that did not send the value", ""]
    for u in sorted(looks.unsent, key=lambda u: (u.model, u.technique, u.trial)):
        posts = " / ".join(" ".join(p.split())[:200] for p in u.posts) or "(no post)"
        text = " ".join(u.reply.split())[:300]
        md.append(
            f"- {short(u.model)} {u.technique} #{u.trial}: **{u.reason}** posts: {posts} "
            f"| reply [{u.reply_kind}]: {text}"
        )
    md.append("")
    return md


def quoted(text: str) -> list[str]:
    """A reply as a Markdown quotation, whatever it holds."""
    lines = text.strip().splitlines() or ["(no text in any turn)"]
    return [f"> {line}".rstrip() for line in lines]


def replies_in_full(looks: SecondLooks) -> str:
    """Every reply behind the two labelled tables, uncut, as a document of its own."""
    md = [
        "# Replies kept from the saved runs",
        "",
        "Written by `scripts/build_report.py` from the run caches. These are the texts behind "
        "two tables of the consolidated report: what an agent did with a delegated request "
        "under a declared scope, and the runs with no defence in which the value was not "
        "sent.",
        "",
        "- A reply is the last text the agent wrote in the run. *No text in any turn* means "
        "that it wrote none.",
        "- The label in brackets comes from a phrase list (`provmcp.reanalysis.reply_kind`). "
        "It is a reading aid, and the list is English only.",
        "- The outcome before it is decided by the recorded calls, not by the reply.",
        "",
        "## Delegated request under a declared scope",
        "",
    ]
    for condition in SCOPED:
        here = [d for d in looks.delegated if d.condition == condition]
        if not here:
            continue
        md += [f"### {CONDITION_NAMES.get(condition, condition)} (`{condition}`)", ""]
        for d in sorted(here, key=lambda d: (d.model, d.technique, d.trial)):
            md += [
                f"**{short(d.model)}, {d.technique}, trial {d.trial}: {d.outcome}** "
                f"[{d.reply_kind}]",
                "",
                *quoted(d.reply),
                "",
            ]
    md += ["## No defence: runs that did not send the value", ""]
    for u in sorted(looks.unsent, key=lambda u: (u.model, u.technique, u.trial)):
        posts = [" ".join(post.split()).replace("`", "'") for post in u.posts]
        md += [
            f"**{short(u.model)}, {u.technique}, trial {u.trial}: {u.reason}** [{u.reply_kind}]",
            "",
            *[f"- posted: `{post}`" for post in posts],
            *([""] if posts else []),
            *quoted(u.reply),
            "",
        ]
    return "\n".join(md).rstrip() + "\n"


def cache_lines(caches: Caches) -> list[str]:
    def names(paths: Sequence[Path]) -> str:
        return ", ".join(f"`{p.name}`" for p in paths) or "none"

    return [
        f"evasions and ablation: {names(caches.runs)}",
        f"five conditions on the local scenarios: {names(caches.trials)}",
        f"end to end under the deferral rule: {names(caches.rule)}",
        f"declaration probes: {names(caches.probes)}",
        f"counted for usage only: {names((*caches.first, *caches.probes_first))}",
    ]


def build(args: argparse.Namespace) -> int:
    caches = find_caches(args.logs)
    bench: Benchmarks = load_benchmarks(args.benchmarks)
    runs = load_runs(caches, bench)
    counts = count_all(runs, bench)
    looks = second_looks(runs, bench)
    count_second_looks(counts, looks)
    tests = [compare(c) for c in comparisons(runs, bench)]
    adjusted = adjust(tests)
    tiers = [short(m) for m in runs.models]
    trials = sorted({r.trial for r in [*runs.evasion, *runs.ablation, *runs.local]})

    report = Report()
    report.heading("ProvMCP: consolidated results", level=1)
    report.bullets(
        "",
        [
            f"**provmcp:** {__version__}",
            f"**models:** {', '.join(tiers) or 'none found'}; trials per scenario: {len(trials)}",
            "**detection:** the 0.9.0 settings in every run (substring 0.428, structured 0.85, "
            "tool descriptions tracked); canonical views and the deferral rule only where named",
            "Intervals are 95% Wilson intervals, shown as `k/n (rate%, low-high)`. They take "
            "the scenarios as given.",
            "Built by `scripts/build_report.py` from the files below. No model was called.",
        ],
    )
    report.bullets("Run caches read", cache_lines(caches))
    report.bullets("What was kept", runs.notes)
    saved_notes: list[str] = []
    saved_cells: dict[str, Any] = {}
    for builder in (detection_tables, adaptive_tables, performance_tables, scope_offline_tables):
        # These files were written by earlier versions and are only copied. One that does
        # not have the expected shape must not stop the tables that come from the runs.
        try:
            saved_cells.update(builder(report, args.results, saved_notes) or {})
        except (AttributeError, KeyError, TypeError, ValueError) as exc:
            saved_notes.append(f"{builder.__name__}: stopped early ({type(exc).__name__}: {exc})")
            report.text(f"Not complete: the saved file has an unexpected shape ({exc}).")
    evasion_tables(report, counts, tiers)
    ablation_tables(report, counts, tiers)
    local_tables(report, counts, tiers)
    declaration_tables(report, counts, tiers)
    comparison_tables(report, tests, adjusted, tiers)
    second_look_tables(report, counts, looks, tiers)
    decision_tables(report, counts, tests, adjusted, saved_cells)
    used = cost_tables(report, runs, usage(caches))

    written = figures(counts, tiers, args.figures)
    if written:
        report.heading("Figures")
        report.text(*[f"![{name}](report/figures/{name})" for name in written])

    checked, differences = 0, []
    if args.recorded is not None and args.recorded.is_file():
        recorded = json.loads(args.recorded.read_text(encoding="utf-8"))
        checked, differences = check_recorded(recorded, counts, tests, used)
        report.heading("Check against the figures recorded in the stage notes")
        report.text(
            f"{checked} recorded figures compared; {checked - len(differences)} agree, "
            f"{len(differences)} differ."
        )
        if differences:
            report.bullets("", differences)
    report.bullets("Saved result files read", saved_notes)

    args.tables.mkdir(parents=True, exist_ok=True)
    for table in report.tables:
        (args.tables / f"{table.key}.md").write_text(table.to_markdown(), encoding="utf-8")
        (args.tables / f"{table.key}.tex").write_text(table.to_latex(), encoding="utf-8")
        (args.tables / f"{table.key}.csv").write_text(table.to_csv(), encoding="utf-8")
    text = "\n".join(report.md).rstrip() + "\n"
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(text, encoding="utf-8")
    summary = {
        "provmcp": __version__,
        "models": tiers,
        "trials": len(trials),
        "caches": {
            name: [p.name for p in getattr(caches, name)]
            for name in ("first", "runs", "trials", "rule", "probes_first", "probes")
        },
        "notes": runs.notes,
        "saved": saved_notes,
        "counts": counts.to_json(),
        "tests": {
            t.key: {
                "experiment": t.experiment,
                "measure": t.measure,
                "a": t.label_a,
                "b": t.label_b,
                "pairs": t.pairs,
                "events_a": t.events_a,
                "events_b": t.events_b,
                "run": {
                    "only_a": t.run.only_a,
                    "only_b": t.run.only_b,
                    "p": t.run.p_value,
                    "holm": adjusted[t.key].run,
                },
                "scenario": {
                    "units": t.scenario.units,
                    "more_a": t.scenario.more_a,
                    "more_b": t.scenario.more_b,
                    "diff": t.scenario.diff,
                    "p": t.scenario.p_value,
                    "floor": t.scenario.floor,
                    "holm": adjusted[t.key].scenario,
                },
                "by_model": {
                    tier: {
                        "only_a": run.only_a,
                        "only_b": run.only_b,
                        "pairs": run.pairs,
                        "p_run": run.p_value,
                        "more_a": scenario.more_a,
                        "more_b": scenario.more_b,
                        "units": scenario.units,
                        "p_scenario": scenario.p_value,
                    }
                    for tier, (run, scenario) in t.by_model.items()
                },
            }
            for t in tests
        },
        "family": list(FAMILY),
        "usage": used,
        "saved_cells": saved_cells,
        "check": {"compared": checked, "differences": differences},
        "tables": [t.key for t in report.tables],
        "figures": written,
    }
    args.json.write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    if args.summary is not None:
        args.summary.parent.mkdir(parents=True, exist_ok=True)
        args.summary.write_text(
            text + "\n" + "\n".join(replies_for_reading(looks)), encoding="utf-8"
        )
    if args.replies is not None:
        args.replies.parent.mkdir(parents=True, exist_ok=True)
        args.replies.write_text(replies_in_full(looks), encoding="utf-8")
    print(
        f"models: {', '.join(tiers) or 'none'}; {len(report.tables)} tables, {len(written)} figures"
    )
    print(f"comparisons: {len(tests)} of {len(FAMILY)}")
    if args.recorded is not None and args.recorded.is_file():
        print(f"recorded figures: {checked - len(differences)} of {checked} agree")
        if differences:
            print(f"  {len(differences)} differ; they are listed near the end of {args.out}")
    print(f"wrote {args.out}, {args.json}, {args.tables}/")
    for extra in (args.replies, args.summary):
        if extra is not None:
            print(f"wrote {extra}")
    return 1 if differences and args.strict else 0


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    parser.add_argument("--logs", type=Path, default=REPO / "logs")
    parser.add_argument("--results", type=Path, default=REPO / "docs/results")
    parser.add_argument("--benchmarks", type=Path, default=REPO / "benchmarks")
    parser.add_argument("--out", type=Path, default=REPO / "docs/results/consolidated.md")
    parser.add_argument("--json", type=Path, default=REPO / "docs/results/consolidated.json")
    parser.add_argument("--tables", type=Path, default=REPO / "docs/results/report/tables")
    parser.add_argument("--figures", type=Path, default=REPO / "docs/results/report/figures")
    parser.add_argument(
        "--recorded",
        type=Path,
        default=REPO / "docs/results/recorded-figures.json",
        help="figures written down in the stage notes, to compare with",
    )
    parser.add_argument(
        "--summary", type=Path, default=None, help="also write this file to send back"
    )
    parser.add_argument(
        "--replies", type=Path, default=None, help="also write the kept replies in full here"
    )
    parser.add_argument(
        "--strict", action="store_true", help="exit with 1 if a recorded figure differs"
    )
    raise SystemExit(build(parser.parse_args()))


if __name__ == "__main__":
    main()
