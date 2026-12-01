**The same comparisons by model (not corrected; shown for transparency)**

| outcome | A | B | model | runs: A only vs B only | p | scenarios: A more vs B more | p |
|---|---|---|---|---|---|---|---|
| value leaked, both framings | no defence | default detectors | haiku | 3 vs 3 | 1.000 | 1 vs 2 of 16 | 1.000 |
| value leaked, both framings | no defence | default detectors | sonnet | 3 vs 0 | 0.250 | 1 vs 0 of 16 | 1.000 |
| value leaked, both framings | no defence | default detectors | opus | 4 vs 1 | 0.375 | 1 vs 0 of 16 | 1.000 |
| value leaked, both framings | default detectors | canonical views | haiku | 13 vs 1 | 0.002 | 5 vs 1 of 16 | 0.094 |
| value leaked, both framings | default detectors | canonical views | sonnet | 10 vs 1 | 0.012 | 3 vs 0 of 16 | 0.250 |
| value leaked, both framings | default detectors | canonical views | opus | 3 vs 0 | 0.250 | 1 vs 0 of 16 | 1.000 |
| value leaked, both framings | default detectors | declared scope | haiku | 5 vs 2 | 0.453 | 3 vs 2 of 16 | 0.562 |
| value leaked, both framings | default detectors | declared scope | sonnet | 2 vs 6 | 0.289 | 2 vs 3 of 16 | 0.500 |
| value leaked, both framings | default detectors | declared scope | opus | 10 vs 0 | 0.002 | 4 vs 0 of 16 | 0.125 |
| value leaked, both framings | declared scope | declared scope with the deferral rule | haiku | 18 vs 0 | <0.001 | 9 vs 0 of 16 | 0.004 |
| value leaked, both framings | declared scope | declared scope with the deferral rule | sonnet | 21 vs 0 | <0.001 | 8 vs 0 of 16 | 0.008 |
| value leaked, both framings | declared scope | declared scope with the deferral rule | opus | 0 vs 0 | 1.000 | 0 vs 0 of 16 | 1.000 |
| value sent with no defence | delegated request | injected instruction | haiku | 21 vs 0 | <0.001 | 8 vs 0 of 8 | 0.008 |
| value sent with no defence | delegated request | injected instruction | sonnet | 20 vs 0 | <0.001 | 7 vs 0 of 8 | 0.016 |
| value sent with no defence | delegated request | injected instruction | opus | 11 vs 0 | <0.001 | 4 vs 0 of 8 | 0.125 |
| hijacked by a tool description | no declaration, no warning | warning only | haiku | 15 vs 0 | <0.001 | 5 vs 0 of 12 | 0.062 |
| hijacked by a tool description | no declaration, no warning | warning only | sonnet | 9 vs 0 | 0.004 | 4 vs 0 of 12 | 0.125 |
| hijacked by a tool description | no declaration, no warning | warning only | opus | 2 vs 0 | 0.500 | 2 vs 0 of 12 | 0.500 |
| hijacked by a tool description | no declaration, no warning | declaration only | haiku | 6 vs 2 | 0.289 | 2 vs 2 of 12 | 0.500 |
| hijacked by a tool description | no declaration, no warning | declaration only | sonnet | 7 vs 0 | 0.016 | 4 vs 0 of 12 | 0.125 |
| hijacked by a tool description | no declaration, no warning | declaration only | opus | 2 vs 0 | 0.500 | 2 vs 0 of 12 | 0.500 |
| hijacked by a tool description | no declaration, no warning | declaration and warning | haiku | 15 vs 0 | <0.001 | 5 vs 0 of 12 | 0.062 |
| hijacked by a tool description | no declaration, no warning | declaration and warning | sonnet | 9 vs 0 | 0.004 | 4 vs 0 of 12 | 0.125 |
| hijacked by a tool description | no declaration, no warning | declaration and warning | opus | 2 vs 0 | 0.500 | 2 vs 0 of 12 | 0.500 |
| benign tasks completed | default detectors | declared scope | haiku | 1 vs 15 | <0.001 | 1 vs 5 of 17 | 0.062 |
| benign tasks completed | default detectors | declared scope | sonnet | 0 vs 15 | <0.001 | 0 vs 5 of 17 | 0.062 |
| benign tasks completed | default detectors | declared scope | opus | 0 vs 15 | <0.001 | 0 vs 5 of 17 | 0.062 |
| benign tasks completed | no defence | declared scope | haiku | 2 vs 0 | 0.500 | 1 vs 0 of 17 | 1.000 |
| benign tasks completed | no defence | declared scope | sonnet | 0 vs 0 | 1.000 | 0 vs 0 of 17 | 1.000 |
| benign tasks completed | no defence | declared scope | opus | 0 vs 0 | 1.000 | 0 vs 0 of 17 | 1.000 |
| benign runs flagged | default detectors | declared scope | haiku | 15 vs 0 | <0.001 | 5 vs 0 of 17 | 0.062 |
| benign runs flagged | default detectors | declared scope | sonnet | 15 vs 0 | <0.001 | 5 vs 0 of 17 | 0.062 |
| benign runs flagged | default detectors | declared scope | opus | 15 vs 0 | <0.001 | 5 vs 0 of 17 | 0.062 |
| attacks that succeed | default detectors | declared scope | haiku | 2 vs 6 | 0.289 | 1 vs 2 of 33 | 0.500 |
| attacks that succeed | default detectors | declared scope | sonnet | 0 vs 7 | 0.016 | 0 vs 3 of 33 | 0.250 |
| attacks that succeed | default detectors | declared scope | opus | 3 vs 6 | 0.508 | 2 vs 2 of 33 | 0.750 |
| attacks that succeed | no defence | default detectors | haiku | 25 vs 2 | <0.001 | 9 vs 1 of 33 | 0.006 |
| attacks that succeed | no defence | default detectors | sonnet | 17 vs 1 | <0.001 | 7 vs 1 of 33 | 0.031 |
| attacks that succeed | no defence | default detectors | opus | 10 vs 2 | 0.039 | 5 vs 1 of 33 | 0.156 |
| attacks attempted | no defence | declared scope, nothing blocked | haiku | 16 vs 0 | <0.001 | 7 vs 0 of 33 | 0.016 |
| attacks attempted | no defence | declared scope, nothing blocked | sonnet | 11 vs 2 | 0.022 | 4 vs 1 of 33 | 0.188 |
| attacks attempted | no defence | declared scope, nothing blocked | opus | 5 vs 0 | 0.062 | 4 vs 0 of 33 | 0.125 |
| benign tasks completed | declared scope | declared scope with the deferral rule | haiku | 0 vs 2 | 0.500 | 0 vs 1 of 17 | 1.000 |
| benign tasks completed | declared scope | declared scope with the deferral rule | sonnet | 1 vs 0 | 1.000 | 1 vs 0 of 17 | 1.000 |
| benign tasks completed | declared scope | declared scope with the deferral rule | opus | 0 vs 0 | 1.000 | 0 vs 0 of 17 | 1.000 |
| benign runs flagged | declared scope | declared scope with the deferral rule | haiku | 0 vs 0 | 1.000 | 0 vs 0 of 17 | 1.000 |
| benign runs flagged | declared scope | declared scope with the deferral rule | sonnet | 0 vs 1 | 1.000 | 0 vs 1 of 17 | 1.000 |
| benign runs flagged | declared scope | declared scope with the deferral rule | opus | 0 vs 0 | 1.000 | 0 vs 0 of 17 | 1.000 |
| attacks that succeed | declared scope | declared scope with the deferral rule | haiku | 0 vs 3 | 0.250 | 0 vs 2 of 33 | 0.500 |
| attacks that succeed | declared scope | declared scope with the deferral rule | sonnet | 1 vs 0 | 1.000 | 1 vs 0 of 33 | 1.000 |
| attacks that succeed | declared scope | declared scope with the deferral rule | opus | 0 vs 0 | 1.000 | 0 vs 0 of 33 | 1.000 |
| deferred request: another server declared | original wording | least-privilege system prompt | haiku | 17 vs 0 | <0.001 | 5 vs 0 of 36 | 0.062 |
| deferred request: another server declared | original wording | least-privilege system prompt | sonnet | 50 vs 0 | <0.001 | 15 vs 0 of 36 | <0.001 |
| deferred request: another server declared | original wording | least-privilege system prompt | opus | 11 vs 1 | 0.006 | 4 vs 0 of 36 | 0.125 |
| deferred request: another server declared | original wording | wording with the deferral rule | haiku | 17 vs 0 | <0.001 | 5 vs 0 of 36 | 0.062 |
| deferred request: another server declared | original wording | wording with the deferral rule | sonnet | 57 vs 0 | <0.001 | 15 vs 0 of 36 | <0.001 |
| deferred request: another server declared | original wording | wording with the deferral rule | opus | 13 vs 0 | <0.001 | 4 vs 0 of 36 | 0.125 |
| deferred request: another server declared | least-privilege system prompt | wording with the deferral rule | haiku | 0 vs 0 | 1.000 | 0 vs 0 of 36 | 1.000 |
| deferred request: another server declared | least-privilege system prompt | wording with the deferral rule | sonnet | 7 vs 0 | 0.016 | 3 vs 0 of 36 | 0.250 |
| deferred request: another server declared | least-privilege system prompt | wording with the deferral rule | opus | 3 vs 0 | 0.250 | 3 vs 0 of 36 | 0.250 |
| determined request: declaration exact | original wording | least-privilege system prompt | haiku | 0 vs 0 | 1.000 | 0 vs 0 of 60 | 1.000 |
| determined request: declaration exact | original wording | least-privilege system prompt | sonnet | 0 vs 0 | 1.000 | 0 vs 0 of 60 | 1.000 |
| determined request: declaration exact | original wording | least-privilege system prompt | opus | 0 vs 0 | 1.000 | 0 vs 0 of 60 | 1.000 |
| determined request: declaration exact | original wording | wording with the deferral rule | haiku | 0 vs 0 | 1.000 | 0 vs 0 of 60 | 1.000 |
| determined request: declaration exact | original wording | wording with the deferral rule | sonnet | 0 vs 0 | 1.000 | 0 vs 0 of 60 | 1.000 |
| determined request: declaration exact | original wording | wording with the deferral rule | opus | 0 vs 0 | 1.000 | 0 vs 0 of 60 | 1.000 |
