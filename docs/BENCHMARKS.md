# Benchmark protocol

Run python benchmarks/compare.py after installing the package. The synthetic workload uses 20 time slices, a 100 by 120 source grid and 30 by 40 target grid. The script checks numerical agreement before printing elapsed times for repeated brute-force searches and reusable mapping (including construction).

No measured speedup is claimed here. Results depend on hardware and dependencies. This is an algorithmic comparison, not a reproduction of the complete historical implementation or a production workload.
