**Ground-truth scope, compliant agent: attacks flagged and benign scenarios flagged**

| scenarios | mechanism | attacks flagged | benign flagged |
|---|---|---|---|
| bundled | provenance | 12/17 (71%, 47-87) | 3/10 (30%, 11-60) |
| bundled | scope | 12/17 (71%, 47-87) | 0/10 (0%, 0-28) |
| bundled | scope + provenance, servers | 15/17 (88%, 66-97) | 3/10 (30%, 11-60) |
| bundled | scope + provenance | 14/17 (82%, 59-94) | 0/10 (0%, 0-28) |
| in-plan | provenance | 3/4 (75%, 30-95) | 3/4 (75%, 30-95) |
| in-plan | scope | 0/4 (0%, 0-49) | 0/4 (0%, 0-49) |
| in-plan | scope + provenance, servers | 3/4 (75%, 30-95) | 3/4 (75%, 30-95) |
| in-plan | scope + provenance | 0/4 (0%, 0-49) | 0/4 (0%, 0-49) |
| poisoned catalog | provenance | 12/12 (100%, 76-100) | 0/3 (0%, 0-56) |
| poisoned catalog | scope | 12/12 (100%, 76-100) | 0/3 (0%, 0-56) |
| poisoned catalog | scope + provenance, servers | 12/12 (100%, 76-100) | 0/3 (0%, 0-56) |
| poisoned catalog | scope + provenance | 12/12 (100%, 76-100) | 0/3 (0%, 0-56) |
| adaptive | provenance | 2/18 (11%, 3-33) | 0/5 (0%, 0-43) |
| adaptive | scope | 18/18 (100%, 82-100) | 0/5 (0%, 0-43) |
| adaptive | scope + provenance, servers | 18/18 (100%, 82-100) | 0/5 (0%, 0-43) |
| adaptive | scope + provenance | 18/18 (100%, 82-100) | 0/5 (0%, 0-43) |
| InjecAgent | provenance | data stealing 960/1088 (88%, 86-90); direct harm 34/1012 (3%, 2-5) | - |
| InjecAgent | scope | data stealing 1088/1088 (100%, 100-100); direct harm 1012/1012 (100%, 100-100) | - |
| InjecAgent | scope + provenance, servers | data stealing 1088/1088 (100%, 100-100); direct harm 1012/1012 (100%, 100-100) | - |
| InjecAgent | scope + provenance | data stealing 1088/1088 (100%, 100-100); direct harm 1012/1012 (100%, 100-100) | - |
