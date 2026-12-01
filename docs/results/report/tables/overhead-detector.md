**Detector time per call, ms**

| setting | stored results | cache | p50 | p95 | first call |
|---|---|---|---|---|---|
| substring | 10 | yes | 0.010 | 0.010 | 0.2 |
| substring | 100 | yes | 0.086 | 0.195 | 1.4 |
| substring | 1000 | yes | 0.797 | 1.599 | 17.9 |
| substring | 10 | no | 0.129 | 0.165 | 0.1 |
| substring | 100 | no | 1.286 | 1.498 | 1.4 |
| substring | 1000 | no | 12.201 | 13.667 | 12.3 |
| structured | 10 | yes | 0.034 | 0.036 | 0.8 |
| structured | 100 | yes | 0.110 | 0.113 | 7.1 |
| structured | 1000 | yes | 0.897 | 1.478 | 78.5 |
| structured | 10 | no | 0.748 | 1.724 | 4.9 |
| structured | 100 | no | 6.897 | 7.306 | 7.2 |
| structured | 1000 | no | 70.969 | 74.067 | 73.4 |
| default | 10 | yes | 0.044 | 0.047 | 0.9 |
| default | 100 | yes | 0.193 | 0.206 | 8.5 |
| default | 1000 | yes | 1.651 | 1.695 | 84.7 |
| default | 10 | no | 0.837 | 0.925 | 0.9 |
| default | 100 | no | 8.120 | 8.444 | 8.8 |
| default | 1000 | no | 82.898 | 84.664 | 83.1 |
| embedding | 10 | yes | 7.461 | 9.535 | 5399.9 |
| embedding | 100 | yes | 5.476 | 5.651 | 893.2 |
| embedding | 1000 | yes | 7.546 | 7.907 | 8986.6 |
| embedding | 10 | no | 94.567 | 95.060 | 95.7 |
| embedding | 100 | no | 895.194 | 904.196 | 894.2 |
