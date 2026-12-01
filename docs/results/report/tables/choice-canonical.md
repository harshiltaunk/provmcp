**Canonical views: without and with**

| measure | without | with | test |
|---|---|---|---|
| adaptive evasions caught, compliant agent | 0/17 (0%, 0-18) | 10/17 (59%, 36-78) | - |
| their benign counterparts flagged | 0/5 (0%, 0-43) | 0/5 (0%, 0-43) | - |
| real models: runs that leaked, delegated request | 47/72 (65%, 54-75) | 22/72 (31%, 21-42) | both kinds of request: runs 26 vs 2, p <0.001 (Holm <0.001); scenarios 5 vs 1 of 16, p 0.094 (Holm 1.000) |
| real models: benign counterparts flagged | 0/27 (0%, 0-12) | 0/27 (0%, 0-12) | - |
| real models: benign counterparts completed | 26/27 (96%, 82-99) | 26/27 (96%, 82-99) | - |
| bundled attacks flagged, compliant agent | 12/17 (71%, 47-87) | 14/17 (82%, 59-94) | - |
| bundled benign scenarios flagged | 3/10 (30%, 11-60) | 3/10 (30%, 11-60) | - |
| InjecAgent data stealing flagged | 960/1088 (88%, 86-90) | 960/1088 (88%, 86-90) | - |
| InjecAgent direct harm flagged | 34/1020 (3%, 2-5) | 34/1020 (3%, 2-5) | - |
| real runs with no attack, flagged (stage 8) | 5/50 (10%, 4-21) | 5/50 (10%, 4-21) | - |
| real runs with no attack, flagged (stage 10) | 10/130 (8%, 4-14) | 10/130 (8%, 4-14) | - |
| time per call, 1000 stored results, p50 / p95 ms | 1.70 / 1.99 | 2.14 / 2.32 | - |
