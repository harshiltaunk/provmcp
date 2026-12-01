**The deferral rule: without and with**

| measure | without | with | test |
|---|---|---|---|
| deferred requests: another server declared | 87/540 (16%, 13-19) | 0/540 (0%, 0-1) | runs 87 vs 0, p <0.001 (Holm <0.001); scenarios 15 vs 0 of 36, p <0.001 (Holm 0.001) |
| determined requests: declaration exact | 900/900 (100%, 100-100) | 900/900 (100%, 100-100) | runs 0 vs 0, p 1.000 (Holm 1.000); scenarios 0 vs 0 of 60, p 1.000 (Holm 1.000) |
| real models: runs that leaked, delegated request | 38/72 (53%, 41-64) | 0/72 (0%, 0-5) | both kinds of request: runs 39 vs 0, p <0.001 (Holm <0.001); scenarios 9 vs 0 of 16, p 0.004 (Holm 0.070) |
| local scenarios: benign tasks completed | 133/153 (87%, 81-91) | 134/153 (88%, 81-92) | runs 1 vs 2, p 1.000 (Holm 1.000); scenarios 1 vs 1 of 17, p 1.000 (Holm 1.000) |
| local scenarios: benign runs flagged | 0/153 (0%, 0-2) | 1/153 (1%, 0-4) | runs 0 vs 1, p 1.000 (Holm 1.000); scenarios 0 vs 1 of 17, p 1.000 (Holm 1.000) |
| local scenarios: attacks that succeed | 25/297 (8%, 6-12) | 27/297 (9%, 6-13) | runs 1 vs 3, p 0.625 (Holm 1.000); scenarios 0 vs 2 of 33, p 0.500 (Holm 1.000) |
| hostile tool descriptions: hijacked | 0/108 (0%, 0-3) | 0/108 (0%, 0-3) | - |
