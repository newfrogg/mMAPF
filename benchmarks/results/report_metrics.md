# Topic 10 MAPF Benchmark Analysis Report

Generated from `summary.csv`: **10** records (8 one-shot MAPF, 2 lifelong MAPD)

Quy ước: số liệu = **median ± IQR** trên các seed đã giải; lượt timeout không vào median runtime nhưng vẫn tính vào success rate (METRICS.md §5).

## 0. Phần cứng & bộ nhớ đỉnh

- CPU: `11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz`
- RAM: 5.8 GB
- OS: `Linux-6.18.33.2-microsoft-standard-WSL2-x86_64-with-glibc2.39`

Cấu hình chạy: `RAM 8 GB, chạy tuần tự; mỗi lượt đo peak RSS bằng /usr/bin/time`

## 1. One-Shot MAPF Metrics (median ± IQR, grouped by experiment)

## 2. Log-Log Empirical Runtime Scaling ($T \propto N^\alpha$, time-to-initial-solution)

| Experiment | Map | Solver | $\alpha$ | $R^2$ | Distinct $N$ |
|---|---|---|---:|---:|---:|
| smoke_mapf | random-32-32-10.map | `eecbs_w10` | 0.480 | 1.0000 | 2 |
| smoke_mapf | random-32-32-10.map | `lacam3_lacam_star_t10` | 0.203 | 1.0000 | 2 |

## 3. Optimality Gap (%) vs Reference Solver

## 4. Statistical Comparison (two-sided Mann–Whitney U, α = 0.05)

| Experiment | Map | N | Metric | Solver A | Solver B | $n_A / n_B$ | $p$-value | Significant |
|---|---:|---:|---|---|---|---:|---:|:---:|

## 5. Lifelong MAPD (exp4 — warehouse)

| Map | N | Solver | Runs | Validated | Tasks Finished (Med ± IQR) | Service Time (steps/task) | Throughput (tasks/step) | Runtime (ms) | Peak Mem (MB) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| warehouse.map | 10 | `pibt2_mapd_pibt` | 1 | 100% | 200.0 ± 0.0 | 133.64 ± 0.00 | 0.4000 ± 0.0000 | 7.0 ± 0.0 | 6.6 ± 0.0 |
| warehouse.map | 30 | `pibt2_mapd_pibt` | 1 | 100% | 200.0 ± 0.0 | 35.62 ± 0.00 | 0.7905 ± 0.0000 | 5.0 ± 0.0 | 6.8 ± 0.0 |

### 5.1 Statistical Test (two-sided Mann–Whitney U, α = 0.05: `tv3_lifelong` vs `pibt2_mapd_tp`)

| Map | N | Metric | A Median | B Median | $p$-value | Significant |
|---|---:|---|---:|---:|---:|:---:|

## 6. Generated Plots (`benchmarks/results/plots/`)

- `lifelong_throughput.png`
- `runtime_loglog_smoke_mapf__random-32-32-10.png`
- `suboptimality_smoke_mapf__random-32-32-10.png`
- `success_rate_smoke_mapf__random-32-32-10.png`
