# metrics

Allocation-free concurrent metrics primitives for Raz.

Version 0.1.0 provides overflow-safe atomic counters and gauges, caller-owned fixed histograms with cumulative snapshots, and a bounded Prometheus text exporter for integer counter/gauge samples. Hot-path updates do not allocate or lock.
