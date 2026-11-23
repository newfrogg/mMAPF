# Topic 10 MAPF Benchmark Analysis Report

Generated from `summary.csv`: **150** records (0 one-shot MAPF, 150 lifelong MAPD)

Quy ước: số liệu = **median ± IQR** trên các seed đã giải; lượt timeout không vào median runtime nhưng vẫn tính vào success rate (METRICS.md §5).

## 0. Phần cứng & bộ nhớ đỉnh

- CPU: `Intel(R) Core(TM) i7-9750H CPU @ 2.60GHz`
- RAM: 30.7 GB
- OS: `Linux-7.0.0-42-generic-x86_64-with-glibc2.43`
- Recorded at run time: 2026-11-14T09:57:38.116771+00:00

Cấu hình chạy: `Ngân sách RAM dự kiến 8 GB; chạy tuần tự; mỗi lượt đo peak RSS bằng /usr/bin/time`

## 5. Lifelong MAPD (exp4 — warehouse)

Actual attempts: 150; aggregate measured subprocess wall time: 42.189 s (excludes build/analysis).

| Solver | Attempts | Completed and validated |
|---|---:|---:|
| `pibt2_mapd_pibt` | 50 | 50 |
| `pibt2_mapd_tp` | 50 | 50 |
| `tv3_lifelong` | 50 | 50 |

Metric summaries below include completed, validated runs only.

| Map | N | Solver | Runs | Validated | Tasks Finished (Med ± IQR) | Service Time (steps/task) | Throughput (tasks/step) | Runtime (ms) | Peak Mem (MB) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| warehouse.map | 10 | `pibt2_mapd_pibt` | 10 | 100% | 229.5 ± 14.2 | 102.60 ± 7.78 | 0.4590 ± 0.0285 | 2.0 ± 1.0 | 7.1 ± 0.1 |
| warehouse.map | 10 | `pibt2_mapd_tp` | 10 | 100% | 219.5 ± 7.2 | 116.44 ± 5.80 | 0.4390 ± 0.0145 | 25.5 ± 8.8 | 8.9 ± 0.8 |
| warehouse.map | 10 | `tv3_lifelong` | 10 | 100% | 229.0 ± 6.2 | 110.19 ± 5.09 | 0.4580 ± 0.0125 | 15.3 ± 0.5 | 6.5 ± 0.1 |
| warehouse.map | 20 | `pibt2_mapd_pibt` | 10 | 100% | 404.0 ± 12.5 | 58.74 ± 2.97 | 0.8080 ± 0.0250 | 3.0 ± 0.0 | 7.2 ± 0.1 |
| warehouse.map | 20 | `pibt2_mapd_tp` | 10 | 100% | 376.5 ± 14.2 | 73.04 ± 2.41 | 0.7530 ± 0.0285 | 103.5 ± 73.2 | 11.1 ± 3.1 |
| warehouse.map | 20 | `tv3_lifelong` | 10 | 100% | 402.5 ± 7.0 | 61.01 ± 1.69 | 0.8050 ± 0.0140 | 18.3 ± 0.6 | 7.4 ± 0.1 |
| warehouse.map | 30 | `pibt2_mapd_pibt` | 10 | 100% | 469.0 ± 2.8 | 32.10 ± 1.60 | 0.9380 ± 0.0055 | 4.0 ± 0.0 | 7.4 ± 0.1 |
| warehouse.map | 30 | `pibt2_mapd_tp` | 10 | 100% | 451.5 ± 10.5 | 46.02 ± 2.85 | 0.9030 ± 0.0210 | 289.5 ± 68.5 | 13.4 ± 2.2 |
| warehouse.map | 30 | `tv3_lifelong` | 10 | 100% | 470.0 ± 4.5 | 31.84 ± 1.02 | 0.9400 ± 0.0090 | 21.3 ± 0.5 | 8.3 ± 0.0 |
| warehouse.map | 40 | `pibt2_mapd_pibt` | 10 | 100% | 476.5 ± 4.5 | 25.97 ± 1.39 | 0.9530 ± 0.0090 | 5.0 ± 0.8 | 7.5 ± 0.0 |
| warehouse.map | 40 | `pibt2_mapd_tp` | 10 | 100% | 453.5 ± 3.8 | 46.12 ± 1.38 | 0.9070 ± 0.0075 | 605.5 ± 241.8 | 15.5 ± 5.8 |
| warehouse.map | 40 | `tv3_lifelong` | 10 | 100% | 476.0 ± 4.8 | 26.52 ± 0.87 | 0.9520 ± 0.0095 | 24.0 ± 1.1 | 9.3 ± 0.1 |
| warehouse.map | 50 | `pibt2_mapd_pibt` | 10 | 100% | 476.0 ± 1.8 | 24.61 ± 0.56 | 0.9520 ± 0.0035 | 6.0 ± 1.0 | 7.6 ± 0.1 |
| warehouse.map | 50 | `pibt2_mapd_tp` | 10 | 100% | 451.5 ± 8.0 | 47.20 ± 1.15 | 0.9030 ± 0.0160 | 615.0 ± 134.0 | 16.0 ± 2.1 |
| warehouse.map | 50 | `tv3_lifelong` | 10 | 100% | 477.5 ± 3.8 | 25.11 ± 0.36 | 0.9550 ± 0.0075 | 26.8 ± 1.8 | 10.2 ± 0.0 |

### 5.1 Statistical Test (two-sided Mann–Whitney U, α = 0.05: `tv3_lifelong` vs `pibt2_mapd_tp`)

| Map | N | Metric | A Median | B Median | $p$-value | Significant |
|---|---:|---|---:|---:|---:|:---:|
| warehouse.map | 10 | `throughput` | 0.4580 | 0.4390 | 3.7276e-02 | Yes |
| warehouse.map | 10 | `service_time` | 110.19 | 116.44 | 1.7257e-02 | Yes |
| warehouse.map | 10 | `runtime_ms` | 15.31 | 25.50 | 2.8169e-03 | Yes |
| warehouse.map | 20 | `throughput` | 0.8050 | 0.7530 | 1.7861e-04 | Yes |
| warehouse.map | 20 | `service_time` | 61.01 | 73.04 | 1.8267e-04 | Yes |
| warehouse.map | 20 | `runtime_ms` | 18.29 | 103.50 | 1.8267e-04 | Yes |
| warehouse.map | 30 | `throughput` | 0.9400 | 0.9030 | 2.3956e-04 | Yes |
| warehouse.map | 30 | `service_time` | 31.84 | 46.02 | 1.8267e-04 | Yes |
| warehouse.map | 30 | `runtime_ms` | 21.33 | 289.50 | 1.8165e-04 | Yes |
| warehouse.map | 40 | `throughput` | 0.9520 | 0.9070 | 1.7861e-04 | Yes |
| warehouse.map | 40 | `service_time` | 26.52 | 46.12 | 1.8267e-04 | Yes |
| warehouse.map | 40 | `runtime_ms` | 23.99 | 605.50 | 1.8267e-04 | Yes |
| warehouse.map | 50 | `throughput` | 0.9550 | 0.9030 | 1.7562e-04 | Yes |
| warehouse.map | 50 | `service_time` | 25.11 | 47.20 | 1.8267e-04 | Yes |
| warehouse.map | 50 | `runtime_ms` | 26.76 | 615.00 | 1.8267e-04 | Yes |

### 5.1 Statistical Test (two-sided Mann–Whitney U, α = 0.05: `tv3_lifelong` vs `pibt2_mapd_pibt`)

| Map | N | Metric | A Median | B Median | $p$-value | Significant |
|---|---:|---|---:|---:|---:|:---:|
| warehouse.map | 10 | `throughput` | 0.4580 | 0.4590 | 4.9483e-01 | No |
| warehouse.map | 10 | `service_time` | 110.19 | 102.60 | 3.2984e-04 | Yes |
| warehouse.map | 10 | `runtime_ms` | 15.31 | 2.00 | 1.4077e-04 | Yes |
| warehouse.map | 20 | `throughput` | 0.8050 | 0.8080 | 4.0373e-01 | No |
| warehouse.map | 20 | `service_time` | 61.01 | 58.74 | 8.8973e-02 | No |
| warehouse.map | 20 | `runtime_ms` | 18.29 | 3.00 | 8.7450e-05 | Yes |
| warehouse.map | 30 | `throughput` | 0.9400 | 0.9380 | 5.9545e-01 | No |
| warehouse.map | 30 | `service_time` | 31.84 | 32.10 | 9.0972e-01 | No |
| warehouse.map | 30 | `runtime_ms` | 21.33 | 4.00 | 6.3864e-05 | Yes |
| warehouse.map | 40 | `throughput` | 0.9520 | 0.9530 | 2.8479e-01 | No |
| warehouse.map | 40 | `service_time` | 26.52 | 25.97 | 5.3903e-02 | No |
| warehouse.map | 40 | `runtime_ms` | 23.99 | 5.00 | 1.3093e-04 | Yes |
| warehouse.map | 50 | `throughput` | 0.9550 | 0.9520 | 6.4577e-01 | No |
| warehouse.map | 50 | `service_time` | 25.11 | 24.61 | 4.5864e-03 | Yes |
| warehouse.map | 50 | `runtime_ms` | 26.76 | 6.00 | 1.4077e-04 | Yes |

### 5.1 Statistical Test (two-sided Mann–Whitney U, α = 0.05: `pibt2_mapd_pibt` vs `pibt2_mapd_tp`)

| Map | N | Metric | A Median | B Median | $p$-value | Significant |
|---|---:|---|---:|---:|---:|:---:|
| warehouse.map | 10 | `throughput` | 0.4590 | 0.4390 | 1.0080e-02 | Yes |
| warehouse.map | 10 | `service_time` | 102.60 | 116.44 | 1.8267e-04 | Yes |
| warehouse.map | 10 | `runtime_ms` | 2.00 | 25.50 | 1.3993e-04 | Yes |
| warehouse.map | 20 | `throughput` | 0.8080 | 0.7530 | 1.8063e-04 | Yes |
| warehouse.map | 20 | `service_time` | 58.74 | 73.04 | 1.8267e-04 | Yes |
| warehouse.map | 20 | `runtime_ms` | 3.00 | 103.50 | 8.7450e-05 | Yes |
| warehouse.map | 30 | `throughput` | 0.9380 | 0.9030 | 2.3697e-04 | Yes |
| warehouse.map | 30 | `service_time` | 32.10 | 46.02 | 1.8267e-04 | Yes |
| warehouse.map | 30 | `runtime_ms` | 4.00 | 289.50 | 6.3403e-05 | Yes |
| warehouse.map | 40 | `throughput` | 0.9530 | 0.9070 | 1.7661e-04 | Yes |
| warehouse.map | 40 | `service_time` | 25.97 | 46.12 | 1.8267e-04 | Yes |
| warehouse.map | 40 | `runtime_ms` | 5.00 | 605.50 | 1.3093e-04 | Yes |
| warehouse.map | 50 | `throughput` | 0.9520 | 0.9030 | 1.6973e-04 | Yes |
| warehouse.map | 50 | `service_time` | 24.61 | 47.20 | 1.8267e-04 | Yes |
| warehouse.map | 50 | `runtime_ms` | 6.00 | 615.00 | 1.4077e-04 | Yes |

## 6. Generated Plots (`benchmarks/results/plots/`)

- `lifelong_throughput.png`
