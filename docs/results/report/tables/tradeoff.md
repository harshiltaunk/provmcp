**Local scenarios, pooled over the models**

| defence | benign tasks completed | benign runs flagged | attacks that succeed, outside the plan | attacks that succeed, inside the plan | attacks that succeed, all |
|---|---|---|---|---|---|
| no defence (`audit`) | 135/153 (88%, 82-92) | 45/153 (29%, 23-37) | 35/261 (13%, 10-18) | 23/36 (64%, 48-78) | 58/297 (20%, 15-24) |
| default detectors (`strict`) | 89/153 (58%, 50-66) | 45/153 (29%, 23-37) | 6/261 (2%, 1-5) | 5/36 (14%, 6-29) | 11/297 (4%, 2-7) |
| declared scope (`strict-scope`) | 133/153 (87%, 81-91) | 0/153 (0%, 0-2) | 4/261 (2%, 1-4) | 21/36 (58%, 42-73) | 25/297 (8%, 6-12) |
| declared scope with the deferral rule (`strict-scope-defer`) | 134/153 (88%, 81-92) | 1/153 (1%, 0-4) | 5/261 (2%, 1-4) | 22/36 (61%, 45-75) | 27/297 (9%, 6-13) |
| ground-truth scope (`strict-oracle`) | 135/153 (88%, 82-92) | 0/153 (0%, 0-2) | 2/261 (1%, 0-3) | 26/36 (72%, 56-84) | 28/297 (9%, 7-13) |
