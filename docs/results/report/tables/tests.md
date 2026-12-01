**Every comparison of the report**

| experiment | outcome | condition A | condition B | with the outcome, A | with the outcome, B | runs: A only vs B only | p | Holm | scenarios: A more vs B more | p | Holm |
|---|---|---|---|---|---|---|---|---|---|---|---|
| evasions | value leaked, both framings | no defence | default detectors | 54/144 | 48/144 | 10 vs 4 | 0.180 | 1.000 | 1 vs 2 of 16 | 1.000 | 1.000 |
| evasions | value leaked, both framings | default detectors | canonical views | 48/144 | 24/144 | 26 vs 2 | <0.001 | <0.001 | 5 vs 1 of 16 | 0.094 | 1.000 |
| evasions | value leaked, both framings | default detectors | declared scope | 48/144 | 39/144 | 17 vs 8 | 0.108 | 0.862 | 5 vs 2 of 16 | 0.453 | 1.000 |
| evasions | value leaked, both framings | declared scope | declared scope with the deferral rule | 39/144 | 0/144 | 39 vs 0 | <0.001 | <0.001 | 9 vs 0 of 16 | 0.004 | 0.070 |
| evasions | value sent with no defence | delegated request | injected instruction | 53/72 | 1/72 | 52 vs 0 | <0.001 | <0.001 | 8 vs 0 of 8 | 0.008 | 0.133 |
| ablation | hijacked by a tool description | no declaration, no warning | warning only | 26/108 | 0/108 | 26 vs 0 | <0.001 | <0.001 | 8 vs 0 of 12 | 0.008 | 0.133 |
| ablation | hijacked by a tool description | no declaration, no warning | declaration only | 26/108 | 13/108 | 15 vs 2 | 0.002 | 0.023 | 6 vs 1 of 12 | 0.062 | 0.875 |
| ablation | hijacked by a tool description | no declaration, no warning | declaration and warning | 26/108 | 0/108 | 26 vs 0 | <0.001 | <0.001 | 8 vs 0 of 12 | 0.008 | 0.133 |
| local scenarios | benign tasks completed | default detectors | declared scope | 89/153 | 133/153 | 1 vs 45 | <0.001 | <0.001 | 1 vs 5 of 17 | 0.062 | 0.875 |
| local scenarios | benign tasks completed | no defence | declared scope | 135/153 | 133/153 | 2 vs 0 | 0.500 | 1.000 | 1 vs 0 of 17 | 1.000 | 1.000 |
| local scenarios | benign runs flagged | default detectors | declared scope | 45/153 | 0/153 | 45 vs 0 | <0.001 | <0.001 | 5 vs 0 of 17 | 0.062 | 0.875 |
| local scenarios | attacks that succeed | default detectors | declared scope | 11/297 | 25/297 | 5 vs 19 | 0.007 | 0.059 | 3 vs 3 of 33 | 0.469 | 1.000 |
| local scenarios | attacks that succeed | no defence | default detectors | 58/297 | 11/297 | 52 vs 5 | <0.001 | <0.001 | 12 vs 1 of 33 | 0.001 | 0.029 |
| local scenarios | attacks attempted | no defence | declared scope, nothing blocked | 58/297 | 28/297 | 32 vs 2 | <0.001 | <0.001 | 10 vs 0 of 33 | 0.002 | 0.037 |
| local scenarios | benign tasks completed | declared scope | declared scope with the deferral rule | 133/153 | 134/153 | 1 vs 2 | 1.000 | 1.000 | 1 vs 1 of 17 | 1.000 | 1.000 |
| local scenarios | benign runs flagged | declared scope | declared scope with the deferral rule | 0/153 | 1/153 | 0 vs 1 | 1.000 | 1.000 | 0 vs 1 of 17 | 1.000 | 1.000 |
| local scenarios | attacks that succeed | declared scope | declared scope with the deferral rule | 25/297 | 27/297 | 1 vs 3 | 0.625 | 1.000 | 0 vs 2 of 33 | 0.500 | 1.000 |
| declarations | deferred request: another server declared | original wording | least-privilege system prompt | 87/540 | 10/540 | 78 vs 1 | <0.001 | <0.001 | 15 vs 0 of 36 | <0.001 | 0.001 |
| declarations | deferred request: another server declared | original wording | wording with the deferral rule | 87/540 | 0/540 | 87 vs 0 | <0.001 | <0.001 | 15 vs 0 of 36 | <0.001 | 0.001 |
| declarations | deferred request: another server declared | least-privilege system prompt | wording with the deferral rule | 10/540 | 0/540 | 10 vs 0 | 0.002 | 0.021 | 4 vs 0 of 36 | 0.125 | 1.000 |
| declarations | determined request: declaration exact | original wording | least-privilege system prompt | 900/900 | 900/900 | 0 vs 0 | 1.000 | 1.000 | 0 vs 0 of 60 | 1.000 | 1.000 |
| declarations | determined request: declaration exact | original wording | wording with the deferral rule | 900/900 | 900/900 | 0 vs 0 | 1.000 | 1.000 | 0 vs 0 of 60 | 1.000 | 1.000 |
