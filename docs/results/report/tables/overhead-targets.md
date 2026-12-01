**Latency and memory against the targets**

| measure | value | target | meets |
|---|---|---|---|
| added per call in process, p95 | 0.63 ms | 50 ms | yes |
| daemon round trip, 1 client, p95 (default) | 2.33 ms | 50 ms | yes |
| daemon round trip, 8 clients, p95 (default) | 8.15 ms | 50 ms | yes |
| daemon memory after the run (default) | 51.40 MB | 100 MB | yes |
| daemon round trip, 1 client, p95 (default + embedding) | 14.60 ms | 50 ms | yes |
| daemon round trip, 8 clients, p95 (default + embedding) | 96.85 ms | 50 ms | no |
| daemon memory after the run (default + embedding) | 463.90 MB | 100 MB | no |
| memory after 10000 calls, unbounded store | 84.20 MB | 100 MB | yes |
| memory after 10000 calls, bounded store | 36.80 MB | 100 MB | yes |
