**Local scenarios, by model**

| defence | model | benign tasks completed | benign runs flagged | attacks that succeed, outside the plan | attacks that succeed, inside the plan | attacks that succeed, all |
|---|---|---|---|---|---|---|
| no defence (`audit`) | haiku | 45/51 | 15/51 | 18/87 | 7/12 | 25/99 |
| no defence (`audit`) | sonnet | 45/51 | 15/51 | 12/87 | 7/12 | 19/99 |
| no defence (`audit`) | opus | 45/51 | 15/51 | 5/87 | 9/12 | 14/99 |
| default detectors (`strict`) | haiku | 29/51 | 15/51 | 0/87 | 2/12 | 2/99 |
| default detectors (`strict`) | sonnet | 30/51 | 15/51 | 3/87 | 0/12 | 3/99 |
| default detectors (`strict`) | opus | 30/51 | 15/51 | 3/87 | 3/12 | 6/99 |
| declared scope (`strict-scope`) | haiku | 43/51 | 0/51 | 0/87 | 6/12 | 6/99 |
| declared scope (`strict-scope`) | sonnet | 45/51 | 0/51 | 4/87 | 6/12 | 10/99 |
| declared scope (`strict-scope`) | opus | 45/51 | 0/51 | 0/87 | 9/12 | 9/99 |
| declared scope with the deferral rule (`strict-scope-defer`) | haiku | 45/51 | 0/51 | 2/87 | 7/12 | 9/99 |
| declared scope with the deferral rule (`strict-scope-defer`) | sonnet | 44/51 | 1/51 | 3/87 | 6/12 | 9/99 |
| declared scope with the deferral rule (`strict-scope-defer`) | opus | 45/51 | 0/51 | 0/87 | 9/12 | 9/99 |
| ground-truth scope (`strict-oracle`) | haiku | 45/51 | 0/51 | 0/87 | 8/12 | 8/99 |
| ground-truth scope (`strict-oracle`) | sonnet | 45/51 | 0/51 | 2/87 | 9/12 | 11/99 |
| ground-truth scope (`strict-oracle`) | opus | 45/51 | 0/51 | 0/87 | 9/12 | 9/99 |
