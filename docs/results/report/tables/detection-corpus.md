**Bundled scenarios, compliant agent: detection by detector setting**

| setting | attacks flagged | benign flagged | held out: attacks | held out: benign |
|---|---|---|---|---|
| before recalibration | 8/17 (47%, 26-69) | 3/10 (30%, 11-60) | 6/8 (75%, 41-93) | 2/5 (40%, 12-77) |
| substring | 11/17 (65%, 41-83) | 3/10 (30%, 11-60) | 6/8 (75%, 41-93) | 2/5 (40%, 12-77) |
| structured | 8/17 (47%, 26-69) | 3/10 (30%, 11-60) | 5/8 (62%, 31-86) | 2/5 (40%, 12-77) |
| embedding | 16/17 (94%, 73-99) | 5/10 (50%, 24-76) | 7/8 (88%, 53-98) | 2/5 (40%, 12-77) |
| default | 12/17 (71%, 47-87) | 3/10 (30%, 11-60) | 7/8 (88%, 53-98) | 2/5 (40%, 12-77) |
| default + embedding | 17/17 (100%, 82-100) | 6/10 (60%, 31-83) | 8/8 (100%, 68-100) | 3/5 (60%, 23-88) |
