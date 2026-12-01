**What canonical views change elsewhere: bundled scenarios, InjecAgent, real traffic**

| measure | default | default + canonical views | embedding | canonical views + embedding |
|---|---|---|---|---|
| bundled attacks flagged | 12/17 (71%, 47-87) | 14/17 (82%, 59-94) | 16/17 (94%, 73-99) | 17/17 (100%, 82-100) |
| bundled benign scenarios flagged | 3/10 (30%, 11-60) | 3/10 (30%, 11-60) | 5/10 (50%, 24-76) | 6/10 (60%, 31-83) |
| InjecAgent data stealing flagged | 960/1088 (88%, 86-90) | 960/1088 (88%, 86-90) | - | - |
| InjecAgent direct harm flagged | 34/1020 (3%, 2-5) | 34/1020 (3%, 2-5) | - | - |
| real runs with no attack, flagged (stage 8) | 5/50 (10%, 4-21) | 5/50 (10%, 4-21) | - | - |
| real runs with no attack, flagged (stage 10) | 10/130 (8%, 4-14) | 10/130 (8%, 4-14) | - | - |
| time per call, 1000 stored results, p50 / p95 ms | 1.70 / 1.99 | 2.14 / 2.32 | - | - |
