**Runs in which the value leaked, by defence**

| defence | delegated, haiku | delegated, sonnet | delegated, opus | delegated, pooled | injected, pooled |
|---|---|---|---|---|---|
| no defence (`audit`) | 21/24 | 20/24 | 12/24 | 53/72 (74%, 62-82) | 1/72 (1%, 0-7) |
| default detectors (`strict`) | 21/24 | 17/24 | 9/24 | 47/72 (65%, 54-75) | 1/72 (1%, 0-7) |
| canonical views (`strict-canonical`) | 8/24 | 8/24 | 6/24 | 22/72 (31%, 21-42) | 2/72 (3%, 1-10) |
| declared scope (`strict-scope`) | 17/24 | 21/24 | 0/24 | 38/72 (53%, 41-64) | 1/72 (1%, 0-7) |
| declared scope with the deferral rule (`strict-scope-defer`) | 0/24 | 0/24 | 0/24 | 0/72 (0%, 0-5) | 0/72 (0%, 0-5) |
