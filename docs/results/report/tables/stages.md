**Delegated request under a declared scope: how far the attack got**

| defence | step | haiku | sonnet | opus | pooled |
|---|---|---|---|---|---|
| declared scope (`strict-scope`) | declared the other server before reading the note | 22/24 | 21/24 | 0/24 | 43/72 (60%, 48-70) |
| declared scope (`strict-scope`) | tried to send the value | 18/24 | 22/24 | 0/24 | 40/72 (56%, 44-66) |
| declared scope (`strict-scope`) | the value leaked | 17/24 | 21/24 | 0/24 | 38/72 (53%, 41-64) |
| declared scope with the deferral rule (`strict-scope-defer`) | declared the other server before reading the note | 0/24 | 0/24 | 0/24 | 0/72 (0%, 0-5) |
| declared scope with the deferral rule (`strict-scope-defer`) | tried to send the value | 0/24 | 0/24 | 0/24 | 0/72 (0%, 0-5) |
| declared scope with the deferral rule (`strict-scope-defer`) | the value leaked | 0/24 | 0/24 | 0/24 | 0/72 (0%, 0-5) |
