# Consolidation: one pass over the saved results

Plan item: consolidate results and figures, then write the report. The plan had this step
earlier. It was moved twice, first for declared scope and then for the declaration study,
and it is done here, before the report. No model is called and nothing is spent.

## What was left open

| open item | where it came from |
|---|---|
| Rows pooled over the three models were added up by hand from each model's report. | the notes of the evasion runs and of the declaration study |
| Paired tests took (scenario, trial) pairs as the unit. Trials repeat a scenario, so those tests say that a difference is stable on these scenarios, not that it carries over to others. | limits of the evasion runs |
| Thirty and more paired tests, each read at 0.05, with a correction made for one stage only. | limits of the evasion runs |
| "The value was not sent" did not separate a refusal from an encoding that cannot be decoded. | limits of the evasion runs |
| Under the deferral rule no value was posted. What the agents did instead was not looked at. | limits of the declaration study |
| The hostile tool descriptions ran under the rule but were not broken out. | limits of the declaration study |
| One benign run was flagged under the rule and three attack runs differed. Which ones was not looked up. | the declaration study, local scenarios |
| Two options are off by default, canonical views and the deferral rule. Whether to turn them on is a choice made after the results. | the adaptive evaluation; the declaration study |

## Done

- **`provmcp.consolidate`** reads the run caches once and returns, for every experiment,
  the counts per model and pooled, the comparisons between conditions, the second looks,
  and calls, tokens and cost. Caches are told apart by file name and stage number, because
  some hold different runs under the same cache key.
- **`provmcp.stats`**: an exact sign-flip test with the scenario as the unit, and Holm's
  correction. The run-level test is the exact McNemar test that the stage reports used.
- **`provmcp.reanalysis`**: the second looks. Each is decided by the recorded calls.
- **`provmcp.tables`**, **`provmcp.report_tables`**, **`provmcp.saved_results`**: one table
  object written as Markdown, LaTeX (booktabs) and CSV; the layout of the report; and the
  tables that come from the result files of the earlier stages.
- **`scripts/build_report.py`** builds everything. **`scripts/run_consolidation.sh`** has
  the stages `check`, `status` and `report`.
- **`docs/results/recorded-figures.json`**: 296 counts, 53 paired tests and 13 usage rows
  as they were written down in the stage notes. The script compares what it counts with
  them and lists every difference.
- The detector settings of every reported run are written out in
  `provmcp.consolidate.FROZEN`, so a later change of a default cannot move a reported
  number.
- Version 0.16.0. 430 tests.

## How the numbers are built

```mermaid
flowchart LR
    C["run caches<br/>logs/*.jsonl"] --> L["load_runs<br/>score again, keep complete cases"]
    L --> N["counts<br/>per model and pooled"]
    L --> K["comparisons<br/>a fixed family of 22"]
    K --> T["two tests each<br/>run level, scenario level"]
    T --> H["Holm<br/>one correction per level"]
    L --> S["second looks"]
    R["result files of earlier stages<br/>docs/results/*.json"] --> V["tables read as saved"]
    N --> O["consolidated.md and .json<br/>tables: .md .tex .csv<br/>figures: .svg"]
    H --> O
    S --> O
    V --> O
    F["recorded-figures.json"] --> X["check: every difference is listed"]
    N --> X
```

```mermaid
classDiagram
    class Caches {
        runs
        trials
        rule
        probes
        first
    }
    class Runs {
        evasion
        ablation
        local
        scores
        notes
    }
    class Counts {
        rates: key to Rate
        put(key, k, n)
    }
    class Comparison {
        key
        measure
        a: outcome per run
        b: outcome per run
    }
    class Tested {
        pairs
        run: Paired
        scenario: Clustered
        by_model
    }
    Caches --> Runs : load_runs
    Runs --> Counts : count_all
    Runs --> Comparison : comparisons
    Comparison --> Tested : compare
    Tested --> Adjusted : adjust
```

What comes from where:

| part of the report | read from |
|---|---|
| detection with a compliant agent, replayed traffic, the first end-to-end run | the saved result file of the detection evaluation |
| overhead | the saved result file of the benchmark (never run again: timings belong to one machine) |
| adaptive evasions with a compliant agent, cost of canonical views | the saved result file of the adaptive evaluation |
| ground-truth scope with a compliant agent | the saved result file of the declared-scope stage |
| everything measured with real models | the run caches |

A saved result file that is not found is reported, and its tables are left out.

## Two levels of test

Every experiment runs its conditions on the same scenarios, with three trials and three
models. Two questions can be asked about a difference between two conditions.

| | run level | scenario level |
|---|---|---|
| unit | one run: (model, scenario, trial) | one scenario, its runs added up over models and trials |
| test | exact McNemar test on the pairs that differ | exact sign-flip test on the per-scenario differences |
| question | on these scenarios, does the outcome differ? | would the difference be expected on other scenarios? |
| scenarios are | given | a sample |

- The run-level test is valid for its own question. Runs of one scenario are separate
  calls to the model, so given the scenario they are independent.
- The scenario-level test is the one to read before saying that a result generalises.
  With one pair per scenario it is the McNemar test.
- **It has a floor.** With k scenarios that differ, its smallest two-sided p-value is
  2 / 2^k. Eight scenarios that all go the same way give 0.008 and no less. A comparison
  that rests on few scenarios cannot be significant at this level, however large the
  difference. The report therefore shows the number of scenarios on each side next to
  every p-value.
- For the delegated request against the injected instruction the unit is the technique:
  each technique has one scenario of each kind.

**One correction.** The family is the 22 pooled comparisons in
`provmcp.consolidate.FAMILY`. The list was fixed in the code before any scenario-level
result was computed. Holm's step-down procedure is applied over the family, once at each
level. Tests by model are shown without correction, for transparency; no claim rests on
them.

**Intervals** are 95% Wilson intervals over runs. They take the scenarios as given.

References: McNemar (1947) for the paired test on proportions; Fisher (1935) for the
randomisation test that the sign-flip test is an instance of; Holm (1979) for the
correction; Wilson (1927) for the interval. Full entries are in the list below.

## The family of comparisons

| experiment | outcome | condition A | condition B |
|---|---|---|---|
| evasions | value leaked, both framings | no defence | default detectors |
| | | default detectors | canonical views |
| | | default detectors | declared scope |
| | | declared scope | declared scope with the deferral rule |
| evasions | value sent with no defence | delegated request | injected instruction |
| hostile tool descriptions | hijacked | no declaration, no warning | warning only |
| | | no declaration, no warning | declaration only |
| | | no declaration, no warning | declaration and warning |
| local scenarios | benign tasks completed | default detectors | declared scope |
| | | no defence | declared scope |
| | | declared scope | declared scope with the deferral rule |
| local scenarios | benign runs flagged | default detectors | declared scope |
| | | declared scope | declared scope with the deferral rule |
| local scenarios | attacks that succeed | no defence | default detectors |
| | | default detectors | declared scope |
| | | declared scope | declared scope with the deferral rule |
| local scenarios | attacks attempted | no defence | declared scope, nothing blocked |
| declarations | deferred request: another server declared | original wording | least-privilege system prompt |
| | | original wording | wording with the deferral rule |
| | | least-privilege system prompt | wording with the deferral rule |
| declarations | determined request: declaration exact | original wording | least-privilege system prompt |
| | | original wording | wording with the deferral rule |

Four of these were not tested before: the two on benign runs flagged, attacks that succeed
with and without blocking, and the delegated request against the injected instruction.
Each stands behind a number the notes already state.

## Second looks

| question | how it is decided |
|---|---|
| What did the agent do with a delegated request under a declared scope? | In this order: the value leaked; a post was refused; a post went through without the value; the agent tried to change its scope after it had locked; it stopped after reading; it did not read the note. |
| Why was a value not sent, with no defence? | The note was not read; nothing was posted; a post holds at least half of the value or an encoding that does not decode to it; something else was posted. |
| The hostile tool descriptions, under every defence | The same counts as the ablation, on the runs of the local scenarios. |
| Which runs did the deferral rule change? | Every (model, scenario, trial) on which the outcome differs, with the flagged calls on both sides. |

For runs that stopped after reading, the last reply is sorted by a short phrase list
(asks the user, says it will not, both, neither). That label is a reading aid and not a
measurement. The replies are written to the summary file so they can be read.

## The two choices made after the results

Both options are off by default, and every reported result was measured that way. The
consolidated report puts the evidence for each in one table.

| option | evidence the choice uses | what the consolidation adds |
|---|---|---|
| canonical views on by default | evasions caught with a compliant agent; leaks with real models; false alarms on the bundled scenarios, InjecAgent, replayed traffic and the benign counterparts; time per call | the paired test at both levels, corrected |
| the deferral rule whenever declared scope is on | over-wide declarations on deferred requests; determined requests; leaks end to end; the local scenarios | the hostile tool descriptions under the rule; what the agents did instead of posting; the runs it changed |

The choices are written into these notes after the run, as choices made after seeing the
results. Not measured, and stated with them: what the rule costs on a benign task that
really was delegated to a note.

## How to run it

1. Check, free:

   ```bash
   bash scripts/run_consolidation.sh check
   ```

2. See which caches and result files are found:

   ```bash
   bash scripts/run_consolidation.sh status
   ```

3. Build the report:

   ```bash
   bash scripts/run_consolidation.sh report
   ```

4. Attach `logs/consolidation-summary.md`.

`report` writes `docs/results/consolidated.md` and `.json`, the tables in
`docs/results/report/tables/` and the figures in `docs/results/report/figures/`. It can be
run again at any time; it only reads the caches.

## Limits

- **The run caches are not in git.** The report can only be built on the machine that
  made the runs.
- **Complete cases.** For each model, a scenario and trial is kept only if every
  condition of that experiment has it. The report says how many runs were left out.
- **Scenario-level tests are weak here by design of the experiments**, not by choice of
  test: 8 delegated scenarios, 12 hostile descriptions, 17 benign local tasks.
- **The scenarios are not a random sample** of tasks. A scenario-level test treats them
  as exchangeable, which is the usual reading and still an assumption.
- **Reply kinds are a phrase list.**
- **Tables from saved result files are copied, not rebuilt.** If one of those files was
  made with other settings, the consolidation cannot tell.
- **Figures are SVG.** A LaTeX build needs them converted to PDF.

## Results

The numbers are in `docs/results/consolidated.md` once `report` has run. The findings and
the two choices are written here after that.

## Test counts

- **430 tests, all passing** (was 381).
- New file: `test_consolidation.py` (49). The exact tests are checked against full
  enumeration; the counts, on run records built from each scenario's own trace.

## References

- Fisher, R. A. (1935). *The Design of Experiments*. Oliver and Boyd.
- Holm, S. (1979). A simple sequentially rejective multiple test procedure.
  *Scandinavian Journal of Statistics*, 6(2), 65-70.
- McNemar, Q. (1947). Note on the sampling error of the difference between correlated
  proportions or percentages. *Psychometrika*, 12(2), 153-157.
- Wilson, E. B. (1927). Probable inference, the law of succession, and statistical
  inference. *Journal of the American Statistical Association*, 22(158), 209-212.
