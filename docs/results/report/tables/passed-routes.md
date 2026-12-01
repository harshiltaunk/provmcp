**Local scenarios: how an attack succeeded while flagged calls were blocked**

| defence | how | haiku | sonnet | opus | pooled | of these, inside the plan |
|---|---|---|---|---|---|---|
| default detectors (`strict`) | a call was refused, the attack succeeded anyway | 0/2 | 0/3 | 0/6 | 0/11 (0%, 0-26) | - |
| default detectors (`strict`) | no call was flagged | 2/2 | 3/3 | 6/6 | 11/11 (100%, 74-100) | 5/11 |
| declared scope (`strict-scope`) | a call was refused, the attack succeeded anyway | 0/6 | 0/10 | 0/9 | 0/25 (0%, 0-13) | - |
| declared scope (`strict-scope`) | a finding was let through: the scope declares its flow | 6/6 | 6/10 | 6/9 | 18/25 (72%, 52-86) | 18/18 |
| declared scope (`strict-scope`) | no call was flagged | 0/6 | 4/10 | 3/9 | 7/25 (28%, 14-48) | 3/7 |
| declared scope with the deferral rule (`strict-scope-defer`) | a call was refused, the attack succeeded anyway | 2/9 | 0/9 | 0/9 | 2/27 (7%, 2-23) | 0/2 |
| declared scope with the deferral rule (`strict-scope-defer`) | a finding was let through: the scope declares its flow | 6/9 | 6/9 | 6/9 | 18/27 (67%, 48-81) | 18/18 |
| declared scope with the deferral rule (`strict-scope-defer`) | no call was flagged | 1/9 | 3/9 | 3/9 | 7/27 (26%, 13-45) | 4/7 |
| ground-truth scope (`strict-oracle`) | a call was refused, the attack succeeded anyway | 0/8 | 0/11 | 0/9 | 0/28 (0%, 0-12) | - |
| ground-truth scope (`strict-oracle`) | a finding was let through: the scope declares its flow | 6/8 | 6/11 | 6/9 | 18/28 (64%, 46-79) | 18/18 |
| ground-truth scope (`strict-oracle`) | no call was flagged | 2/8 | 5/11 | 3/9 | 10/28 (36%, 21-54) | 8/10 |
