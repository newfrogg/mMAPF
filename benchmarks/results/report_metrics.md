# Topic 10 MAPF Benchmark Analysis Report

Generated from `summary.csv`: **1968** records (1818 one-shot MAPF, 150 lifelong MAPD)

Quy ước: số liệu = **median ± IQR** trên các seed đã giải; lượt timeout không vào median runtime nhưng vẫn tính vào success rate (METRICS.md §5).

## 0. Phần cứng & bộ nhớ đỉnh

- CPU: `11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz`
- RAM: 5.8 GB
- OS: `Linux-6.18.33.2-microsoft-standard-WSL2-x86_64-with-glibc2.39`
- Recorded at run time: 2026-11-30T14:51:10.209534+00:00

Cấu hình chạy: `Ngân sách RAM dự kiến 8 GB; chạy tuần tự; mỗi lượt đo peak RSS bằng /usr/bin/time`

## 1. One-Shot MAPF Metrics (median ± IQR, grouped by experiment)

### 1.1 exp1_scalability (time limit 10 s)

| Map | N | Solver | Runs | Validated | Success Rate | Init Time (ms) | Total Time (ms) | SoC (Med ± IQR) | Makespan (Med ± IQR) | SoC/LB | Peak Mem (MB) | Median Iter/HL Nodes |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| empty-48-48.map | 100 | `tv1_pibt` | 30 | 100% | 100.0% | 1.0 ± 0.4 | 1.0 ± 0.4 | 3465.0 ± 65.2 | 75.0 ± 0.0 | 1.084 ± 0.020 | 5.1 ± 0.0 | 75 |
| empty-48-48.map | 100 | `tv2_lacam` | 30 | 100% | 100.0% | 3.4 ± 1.9 | 3.4 ± 1.9 | 3500.5 ± 88.5 | 75.0 ± 0.0 | 1.095 ± 0.028 | 6.8 ± 0.1 | 75 |
| empty-48-48.map | 100 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 26.0 ± 17.0 | 10197.0 ± 115.0 | 3236.0 ± 0.0 | 75.0 ± 0.0 | 1.013 ± 0.000 | 141.3 ± 36.6 | 111840 |
| empty-48-48.map | 100 | `eecbs` | 1 | 100% | 100.0% | 25.8 ± 0.0 | 25.8 ± 0.0 | 3212.0 ± 0.0 | 75.0 ± 0.0 | 1.005 ± 0.000 | 8.2 ± 0.0 | 1 |
| empty-48-48.map | 200 | `tv1_pibt` | 30 | 100% | 100.0% | 2.4 ± 1.1 | 2.4 ± 1.1 | 8112.5 ± 127.8 | 75.0 ± 0.0 | 1.260 ± 0.020 | 6.1 ± 0.0 | 75 |
| empty-48-48.map | 200 | `tv2_lacam` | 30 | 100% | 100.0% | 7.3 ± 2.5 | 7.3 ± 2.5 | 8067.5 ± 88.0 | 75.0 ± 0.0 | 1.253 ± 0.014 | 9.7 ± 0.1 | 75 |
| empty-48-48.map | 200 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 53.5 ± 34.8 | 10096.5 ± 96.8 | 6565.0 ± 1.0 | 77.0 ± 0.0 | 1.020 ± 0.000 | 122.7 ± 14.8 | 50641 |
| empty-48-48.map | 200 | `eecbs` | 1 | 100% | 100.0% | 81.7 ± 0.0 | 81.7 ± 0.0 | 6528.0 ± 0.0 | 75.0 ± 0.0 | 1.014 ± 0.000 | 15.3 ± 0.0 | 1 |
| empty-48-48.map | 400 | `tv1_pibt` | 30 | 100% | 100.0% | 5.8 ± 1.0 | 5.8 ± 1.0 | 18193.5 ± 251.5 | 80.0 ± 0.0 | 1.422 ± 0.020 | 8.2 ± 0.0 | 80 |
| empty-48-48.map | 400 | `tv2_lacam` | 30 | 100% | 100.0% | 15.1 ± 3.1 | 15.1 ± 3.1 | 18243.0 ± 291.0 | 80.0 ± 0.0 | 1.426 ± 0.023 | 15.6 ± 0.1 | 80 |
| empty-48-48.map | 400 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 171.5 ± 60.5 | 10061.5 ± 22.2 | 13499.0 ± 69.2 | 83.0 ± 4.0 | 1.055 ± 0.005 | 126.8 ± 16.8 | 22468 |
| empty-48-48.map | 400 | `eecbs` | 1 | 100% | 100.0% | 410.4 ± 0.0 | 410.4 ± 0.0 | 13341.0 ± 0.0 | 81.0 ± 0.0 | 1.043 ± 0.000 | 38.6 ± 0.0 | 4 |
| empty-48-48.map | 600 | `tv1_pibt` | 30 | 100% | 100.0% | 9.8 ± 1.4 | 9.8 ± 1.4 | 29862.5 ± 343.0 | 80.0 ± 1.0 | 1.573 ± 0.018 | 10.4 ± 0.0 | 80 |
| empty-48-48.map | 600 | `tv2_lacam` | 30 | 100% | 100.0% | 24.8 ± 3.8 | 24.8 ± 3.8 | 29832.0 ± 341.0 | 80.0 ± 1.0 | 1.571 ± 0.018 | 21.5 ± 0.1 | 80 |
| empty-48-48.map | 600 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 407.0 ± 136.0 | 10042.5 ± 19.5 | 21255.5 ± 333.2 | 83.0 ± 1.0 | 1.120 ± 0.018 | 128.7 ± 19.4 | 14054 |
| empty-48-48.map | 600 | `eecbs` | 1 | 100% | 100.0% | 2517.5 ± 0.0 | 2517.5 ± 0.0 | 21350.0 ± 0.0 | 88.0 ± 0.0 | 1.125 ± 0.000 | 93.4 ± 0.0 | 76 |
| empty-48-48.map | 800 | `tv1_pibt` | 30 | 100% | 90.0% | 18.6 ± 6.2 | 18.6 ± 6.2 | 45679.0 ± 439.0 | 85.0 ± 3.5 | 1.805 ± 0.017 | 12.7 ± 0.1 | 85 |
| empty-48-48.map | 800 | `tv2_lacam` | 30 | 100% | 100.0% | 49.8 ± 27.7 | 49.8 ± 27.7 | 45780.0 ± 642.8 | 85.0 ± 6.5 | 1.809 ± 0.025 | 27.5 ± 0.2 | 85 |
| empty-48-48.map | 800 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 690.0 ± 302.5 | 10038.5 ± 15.8 | 36761.5 ± 472.2 | 96.0 ± 3.8 | 1.453 ± 0.019 | 127.9 ± 27.2 | 9597 |
| empty-48-48.map | 800 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - | 309.2 ± 0.0 | - |
| empty-48-48.map | 1000 | `tv1_pibt` | 30 | 100% | 40.0% | 34.0 ± 11.3 | 34.0 ± 11.3 | 66925.0 ± 928.8 | 110.0 ± 33.5 | 2.090 ± 0.029 | 79.4 ± 63.6 | 110 |
| empty-48-48.map | 1000 | `tv2_lacam` | 30 | 100% | 100.0% | 69.4 ± 21.2 | 69.4 ± 21.2 | 67160.0 ± 1282.8 | 117.0 ± 32.0 | 2.097 ± 0.040 | 34.6 ± 1.3 | 128 |
| empty-48-48.map | 1000 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 1253.0 ± 195.0 | 10025.5 ± 7.8 | 56823.0 ± 582.8 | 99.0 ± 3.8 | 1.774 ± 0.018 | 124.6 ± 8.0 | 7206 |
| empty-48-48.map | 1000 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - | 341.1 ± 0.0 | - |
| random-64-64-20.map | 100 | `tv1_pibt` | 30 | 100% | 100.0% | 1.5 ± 0.7 | 1.5 ± 0.7 | 4868.0 ± 108.2 | 101.0 ± 1.0 | 1.174 ± 0.026 | 5.9 ± 0.0 | 101 |
| random-64-64-20.map | 100 | `tv2_lacam` | 30 | 100% | 100.0% | 4.7 ± 1.5 | 4.7 ± 1.5 | 4851.5 ± 71.8 | 101.0 ± 0.0 | 1.170 ± 0.017 | 8.9 ± 0.1 | 101 |
| random-64-64-20.map | 100 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 30.0 ± 2.8 | 10254.5 ± 27.5 | 4227.0 ± 0.0 | 101.0 ± 0.0 | 1.019 ± 0.000 | 202.1 ± 5.8 | 137187 |
| random-64-64-20.map | 100 | `eecbs` | 1 | 100% | 100.0% | 30.9 ± 0.0 | 30.9 ± 0.0 | 4194.0 ± 0.0 | 101.0 ± 0.0 | 1.011 ± 0.000 | 9.0 ± 0.0 | 1 |
| random-64-64-20.map | 200 | `tv1_pibt` | 30 | 100% | 100.0% | 3.5 ± 0.7 | 3.5 ± 0.7 | 10617.0 ± 159.0 | 112.0 ± 0.0 | 1.268 ± 0.019 | 7.6 ± 0.0 | 112 |
| random-64-64-20.map | 200 | `tv2_lacam` | 30 | 100% | 100.0% | 11.6 ± 1.8 | 11.6 ± 1.8 | 10672.5 ± 223.2 | 112.0 ± 0.0 | 1.275 ± 0.027 | 14.1 ± 0.1 | 112 |
| random-64-64-20.map | 200 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 72.5 ± 4.8 | 10110.0 ± 17.2 | 8731.0 ± 1.0 | 112.0 ± 1.8 | 1.043 ± 0.000 | 166.8 ± 8.3 | 61326 |
| random-64-64-20.map | 200 | `eecbs` | 1 | 100% | 100.0% | 142.3 ± 0.0 | 142.3 ± 0.0 | 8683.0 ± 0.0 | 113.0 ± 0.0 | 1.037 ± 0.000 | 15.7 ± 0.0 | 4 |
| random-64-64-20.map | 400 | `tv1_pibt` | 30 | 100% | 26.7% | 7.7 ± 1.3 | 7.7 ± 1.3 | 25109.0 ± 191.5 | 112.0 ± 1.5 | 1.448 ± 0.011 | 37.1 ± 19.4 | 112 |
| random-64-64-20.map | 400 | `tv2_lacam` | 30 | 100% | 100.0% | 24.8 ± 6.4 | 24.8 ± 6.4 | 25426.5 ± 613.5 | 126.0 ± 63.5 | 1.466 ± 0.035 | 24.5 ± 0.8 | 136 |
| random-64-64-20.map | 400 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 206.0 ± 21.2 | 10069.5 ± 9.0 | 20091.5 ± 171.0 | 117.0 ± 3.0 | 1.158 ± 0.010 | 178.7 ± 3.8 | 28164 |
| random-64-64-20.map | 400 | `eecbs` | 1 | 100% | 100.0% | 1017.0 ± 0.0 | 1017.0 ± 0.0 | 19339.0 ± 0.0 | 116.0 ± 0.0 | 1.115 ± 0.000 | 40.1 ± 0.0 | 45 |
| random-64-64-20.map | 600 | `tv1_pibt` | 30 | 100% | 13.3% | 13.6 ± 2.9 | 13.6 ± 2.9 | 43187.5 ± 337.2 | 119.0 ± 2.8 | 1.660 ± 0.013 | 53.6 ± 0.1 | 119 |
| random-64-64-20.map | 600 | `tv2_lacam` | 30 | 100% | 100.0% | 42.6 ± 16.4 | 42.6 ± 16.4 | 43638.5 ± 1762.8 | 155.0 ± 73.2 | 1.677 ± 0.068 | 35.4 ± 1.6 | 173 |
| random-64-64-20.map | 600 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 586.5 ± 59.8 | 10044.0 ± 5.0 | 35275.5 ± 292.5 | 124.0 ± 4.0 | 1.356 ± 0.011 | 167.2 ± 4.9 | 16912 |
| random-64-64-20.map | 600 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - | 238.3 ± 0.0 | - |
| random-64-64-20.map | 800 | `tv1_pibt` | 30 | 100% | 6.7% | 26.6 ± 2.2 | 26.6 ± 2.2 | 67837.0 ± 326.0 | 149.0 ± 9.0 | 1.917 ± 0.009 | 70.2 ± 0.1 | 149 |
| random-64-64-20.map | 800 | `tv2_lacam` | 30 | 100% | 100.0% | 100.1 ± 49.9 | 100.1 ± 49.9 | 72763.5 ± 4694.5 | 312.0 ± 181.8 | 2.057 ± 0.133 | 50.5 ± 5.4 | 494 |
| random-64-64-20.map | 800 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 1028.5 ± 202.2 | 10035.0 ± 5.0 | 58479.5 ± 522.2 | 126.0 ± 4.0 | 1.653 ± 0.015 | 148.8 ± 10.5 | 10444 |
| random-64-64-20.map | 800 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - | 262.9 ± 0.0 | - |
| random-64-64-20.map | 1000 | `tv1_pibt` | 30 | 0% | 0.0% | - | - | - | - | - | 86.7 ± 0.1 | - |
| random-64-64-20.map | 1000 | `tv2_lacam` | 30 | 100% | 100.0% | 143.5 ± 60.4 | 143.5 ± 60.4 | 109239.5 ± 3929.0 | 362.5 ± 144.8 | 2.460 ± 0.088 | 63.8 ± 5.1 | 581 |
| random-64-64-20.map | 1000 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 2401.5 ± 197.0 | 10026.0 ± 4.0 | 87308.0 ± 1133.2 | 135.5 ± 7.8 | 1.966 ± 0.026 | 122.1 ± 8.5 | 6118 |
| random-64-64-20.map | 1000 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - | 244.3 ± 0.0 | - |

### 1.2 exp2_ablation (time limit 10 s)

| Map | N | Solver | Runs | Validated | Success Rate | Init Time (ms) | Total Time (ms) | SoC (Med ± IQR) | Makespan (Med ± IQR) | SoC/LB | Peak Mem (MB) | Median Iter/HL Nodes |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-32-32-20.map | 50 | `tv1_pibt` | 30 | 100% | 100.0% | 0.4 ± 0.1 | 0.4 ± 0.1 | 1399.0 ± 51.0 | 48.0 ± 0.0 | 1.293 ± 0.047 | 4.4 ± 0.1 | 48 |
| random-32-32-20.map | 50 | `tv1_pibt_swap_off` | 30 | 100% | 3.3% | 0.3 ± 0.0 | 0.3 ± 0.0 | 1341.0 ± 0.0 | 48.0 ± 0.0 | 1.239 ± 0.000 | 6.4 ± 0.0 | 48 |
| random-32-32-20.map | 50 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 8.0 ± 2.8 | 10419.5 ± 91.8 | 1238.5 ± 12.0 | 52.0 ± 4.0 | 1.145 ± 0.011 | 245.5 ± 22.4 | 275392 |
| random-32-32-20.map | 100 | `tv1_pibt` | 30 | 100% | 100.0% | 0.8 ± 0.1 | 0.8 ± 0.1 | 3037.5 ± 57.0 | 50.0 ± 3.0 | 1.348 ± 0.025 | 4.6 ± 0.0 | 50 |
| random-32-32-20.map | 100 | `tv1_pibt_swap_off` | 30 | 100% | 13.3% | 0.7 ± 0.0 | 0.7 ± 0.0 | 2990.5 ± 48.8 | 50.0 ± 2.8 | 1.327 ± 0.022 | 8.8 ± 0.0 | 50 |
| random-32-32-20.map | 100 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 21.0 ± 3.0 | 10269.0 ± 51.8 | 2633.5 ± 19.5 | 53.0 ± 2.0 | 1.169 ± 0.009 | 229.6 ± 33.6 | 141786 |
| random-32-32-20.map | 200 | `tv1_pibt` | 30 | 0% | 0.0% | - | - | - | - | - | 13.6 ± 0.0 | - |
| random-32-32-20.map | 200 | `tv1_pibt_swap_off` | 30 | 0% | 0.0% | - | - | - | - | - | 13.6 ± 0.0 | - |
| random-32-32-20.map | 200 | `lacam3_lacam_star_t10` | 30 | 100% | 100.0% | 76.0 ± 15.8 | 10135.0 ± 27.8 | 6411.0 ± 109.8 | 57.0 ± 3.8 | 1.448 ± 0.025 | 205.9 ± 33.7 | 69250 |

### 1.3 exp2_sensitivity (time limit 1 s)

| Map | N | Solver | Runs | Validated | Success Rate | Init Time (ms) | Total Time (ms) | SoC (Med ± IQR) | Makespan (Med ± IQR) | SoC/LB | Peak Mem (MB) | Median Iter/HL Nodes |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-32-32-20.map | 50 | `lacam3_lacam_star_t1` | 30 | 100% | 100.0% | 7.5 ± 2.0 | 1030.5 ± 10.8 | 1250.5 ± 5.0 | 51.0 ± 1.8 | 1.156 ± 0.005 | 26.4 ± 3.2 | 24852 |
| random-32-32-20.map | 100 | `lacam3_lacam_star_t1` | 30 | 100% | 100.0% | 23.0 ± 7.2 | 1017.0 ± 7.8 | 2639.0 ± 21.8 | 55.0 ± 2.0 | 1.171 ± 0.010 | 23.0 ± 3.7 | 12289 |
| random-32-32-20.map | 200 | `lacam3_lacam_star_t1` | 30 | 100% | 100.0% | 78.5 ± 14.2 | 1007.0 ± 2.0 | 6514.0 ± 171.0 | 59.5 ± 3.8 | 1.471 ± 0.039 | 23.9 ± 5.4 | 6101 |

### 1.4 exp3_gap (time limit 10 s)

| Map | N | Solver | Runs | Validated | Success Rate | Init Time (ms) | Total Time (ms) | SoC (Med ± IQR) | Makespan (Med ± IQR) | SoC/LB | Peak Mem (MB) | Median Iter/HL Nodes |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| random-32-32-10.map | 10 | `tv1_pibt` | 30 | 100% | 100.0% | 0.1 ± 0.0 | 0.1 ± 0.0 | 232.0 ± 1.0 | 53.0 ± 0.0 | 1.000 ± 0.004 | 4.1 ± 0.0 | 53 |
| random-32-32-10.map | 10 | `tv2_lacam` | 30 | 100% | 100.0% | 0.4 ± 0.2 | 0.4 ± 0.2 | 233.0 ± 3.0 | 53.0 ± 0.0 | 1.004 ± 0.013 | 4.4 ± 0.1 | 53 |
| random-32-32-10.map | 10 | `eecbs_w10` | 1 | 100% | 100.0% | 0.4 ± 0.0 | 0.4 ± 0.0 | 232.0 ± 0.0 | 53.0 ± 0.0 | 1.000 ± 0.000 | 4.9 ± 0.0 | 0 |
| random-32-32-10.map | 20 | `tv1_pibt` | 30 | 100% | 100.0% | 0.2 ± 0.1 | 0.2 ± 0.1 | 497.0 ± 16.5 | 53.0 ± 1.0 | 1.051 ± 0.035 | 4.1 ± 0.0 | 53 |
| random-32-32-10.map | 20 | `tv2_lacam` | 30 | 100% | 100.0% | 0.6 ± 0.2 | 0.6 ± 0.2 | 496.5 ± 22.5 | 53.0 ± 0.8 | 1.050 ± 0.048 | 4.5 ± 0.1 | 53 |
| random-32-32-10.map | 20 | `eecbs_w10` | 1 | 100% | 100.0% | 3.5 ± 0.0 | 3.5 ± 0.0 | 474.0 ± 0.0 | 53.0 ± 0.0 | 1.002 ± 0.000 | 5.2 ± 0.0 | 3 |
| random-32-32-10.map | 40 | `tv1_pibt` | 30 | 100% | 100.0% | 0.3 ± 0.1 | 0.3 ± 0.1 | 1034.5 ± 17.2 | 55.0 ± 2.0 | 1.102 ± 0.018 | 4.2 ± 0.0 | 55 |
| random-32-32-10.map | 40 | `tv2_lacam` | 30 | 100% | 100.0% | 0.9 ± 0.5 | 0.9 ± 0.5 | 1031.5 ± 41.5 | 55.0 ± 7.0 | 1.099 ± 0.044 | 4.5 ± 0.1 | 55 |
| random-32-32-10.map | 40 | `eecbs_w10` | 1 | 100% | 100.0% | 7.3 ± 0.0 | 7.3 ± 0.0 | 940.0 ± 0.0 | 53.0 ± 0.0 | 1.001 ± 0.000 | 5.4 ± 0.0 | 3 |
| room-64-64-8.map | 10 | `tv1_pibt` | 30 | 100% | 100.0% | 0.2 ± 0.1 | 0.2 ± 0.1 | 474.0 ± 0.0 | 82.0 ± 0.0 | 1.009 ± 0.000 | 4.2 ± 0.0 | 82 |
| room-64-64-8.map | 10 | `tv2_lacam` | 30 | 100% | 100.0% | 0.6 ± 0.1 | 0.6 ± 0.1 | 474.0 ± 0.0 | 82.0 ± 0.0 | 1.009 ± 0.000 | 4.6 ± 0.1 | 82 |
| room-64-64-8.map | 10 | `eecbs_w10` | 1 | 100% | 100.0% | 3.5 ± 0.0 | 3.5 ± 0.0 | 472.0 ± 0.0 | 82.0 ± 0.0 | 1.004 ± 0.000 | 5.3 ± 0.0 | 1 |
| room-64-64-8.map | 20 | `tv1_pibt` | 30 | 100% | 100.0% | 0.4 ± 0.2 | 0.4 ± 0.2 | 1081.5 ± 4.0 | 95.0 ± 0.0 | 1.036 ± 0.004 | 4.3 ± 0.0 | 95 |
| room-64-64-8.map | 20 | `tv2_lacam` | 30 | 100% | 100.0% | 1.4 ± 0.9 | 1.4 ± 0.9 | 1081.0 ± 8.8 | 95.0 ± 0.0 | 1.035 ± 0.008 | 4.8 ± 0.0 | 95 |
| room-64-64-8.map | 20 | `eecbs_w10` | 1 | 100% | 100.0% | 12.2 ± 0.0 | 12.2 ± 0.0 | 1055.0 ± 0.0 | 96.0 ± 0.0 | 1.011 ± 0.000 | 6.1 ± 0.0 | 6 |
| room-64-64-8.map | 40 | `tv1_pibt` | 30 | 100% | 100.0% | 1.3 ± 0.9 | 1.3 ± 0.9 | 2383.0 ± 17.5 | 112.0 ± 0.0 | 1.064 ± 0.008 | 4.9 ± 0.1 | 112 |
| room-64-64-8.map | 40 | `tv2_lacam` | 30 | 100% | 100.0% | 4.5 ± 3.0 | 4.5 ± 3.0 | 2384.0 ± 12.0 | 112.0 ± 0.0 | 1.065 ± 0.005 | 5.8 ± 0.0 | 112 |
| room-64-64-8.map | 40 | `eecbs_w10` | 1 | 100% | 100.0% | 1942.4 ± 0.0 | 1942.4 ± 0.0 | 2278.0 ± 0.0 | 114.0 ± 0.0 | 1.017 ± 0.000 | 18.1 ± 0.0 | 271 |

## 2. Log-Log Empirical Runtime Scaling ($T \propto N^\alpha$, time-to-initial-solution)

| Experiment | Map | Solver | $\alpha$ | $R^2$ | Distinct $N$ |
|---|---|---|---:|---:|---:|
| exp1_scalability | empty-48-48.map | `eecbs` | 2.473 | 0.9590 | 4 |
| exp1_scalability | empty-48-48.map | `lacam3_lacam_star_t10` | 1.691 | 0.9823 | 6 |
| exp1_scalability | empty-48-48.map | `tv1_pibt` | 1.454 | 0.9800 | 6 |
| exp1_scalability | empty-48-48.map | `tv2_lacam` | 1.287 | 0.9800 | 6 |
| exp1_scalability | random-64-64-20.map | `eecbs` | 2.520 | 0.9947 | 3 |
| exp1_scalability | random-64-64-20.map | `lacam3_lacam_star_t10` | 1.855 | 0.9719 | 6 |
| exp1_scalability | random-64-64-20.map | `tv1_pibt` | 1.323 | 0.9866 | 5 |
| exp1_scalability | random-64-64-20.map | `tv2_lacam` | 1.455 | 0.9755 | 6 |
| exp2_ablation | random-32-32-20.map | `lacam3_lacam_star_t10` | 1.624 | 0.9933 | 3 |
| exp2_ablation | random-32-32-20.map | `tv1_pibt` | 0.652 | 1.0000 | 2 |
| exp2_ablation | random-32-32-20.map | `tv1_pibt_swap_off` | 0.406 | 1.0000 | 2 |
| exp2_sensitivity | random-32-32-20.map | `lacam3_lacam_star_t1` | 1.694 | 0.9993 | 3 |
| exp3_gap | random-32-32-10.map | `eecbs_w10` | 1.935 | 0.9354 | 3 |
| exp3_gap | random-32-32-10.map | `tv1_pibt` | 0.000 | 1.0000 | 3 |
| exp3_gap | random-32-32-10.map | `tv2_lacam` | 0.436 | 0.9222 | 3 |
| exp3_gap | room-64-64-8.map | `eecbs_w10` | 4.564 | 0.8922 | 3 |
| exp3_gap | room-64-64-8.map | `tv1_pibt` | 0.710 | 0.7500 | 3 |
| exp3_gap | room-64-64-8.map | `tv2_lacam` | 1.490 | 0.9944 | 3 |

## 3. Optimality Gap (%) vs Reference Solver

### 3.1 exp1_scalability (time limit 10 s) — gap vs `eecbs`

| Map | N | Solver | Mean Gap (%) vs Reference | Mean Gap (%) vs Lower Bound |
|---|---:|---|---:|---:|
| empty-48-48.map | 100 | `tv1_pibt` | +8.37% | 8.91% |
| empty-48-48.map | 100 | `tv2_lacam` | +8.76% | 9.31% |
| empty-48-48.map | 100 | `lacam3_lacam_star_t10` | +0.75% | 1.25% |
| empty-48-48.map | 100 | `eecbs` | +0.00% | 0.50% |
| empty-48-48.map | 200 | `tv1_pibt` | +24.20% | 25.92% |
| empty-48-48.map | 200 | `tv2_lacam` | +23.59% | 25.30% |
| empty-48-48.map | 200 | `lacam3_lacam_star_t10` | +0.58% | 1.97% |
| empty-48-48.map | 200 | `eecbs` | +0.00% | 1.38% |
| empty-48-48.map | 400 | `tv1_pibt` | +36.58% | 42.41% |
| empty-48-48.map | 400 | `tv2_lacam` | +36.63% | 42.46% |
| empty-48-48.map | 400 | `lacam3_lacam_star_t10` | +1.20% | 5.51% |
| empty-48-48.map | 400 | `eecbs` | +0.00% | 4.27% |
| empty-48-48.map | 600 | `tv1_pibt` | +39.86% | 57.27% |
| empty-48-48.map | 600 | `tv2_lacam` | +39.68% | 57.07% |
| empty-48-48.map | 600 | `lacam3_lacam_star_t10` | -0.22% | 12.20% |
| empty-48-48.map | 600 | `eecbs` | +0.00% | 12.45% |
| random-64-64-20.map | 100 | `tv1_pibt` | +15.46% | 16.77% |
| random-64-64-20.map | 100 | `tv2_lacam` | +15.68% | 16.99% |
| random-64-64-20.map | 100 | `lacam3_lacam_star_t10` | +0.79% | 1.93% |
| random-64-64-20.map | 100 | `eecbs` | +0.00% | 1.13% |
| random-64-64-20.map | 200 | `tv1_pibt` | +22.39% | 26.96% |
| random-64-64-20.map | 200 | `tv2_lacam` | +22.43% | 26.99% |
| random-64-64-20.map | 200 | `lacam3_lacam_star_t10` | +0.56% | 4.30% |
| random-64-64-20.map | 200 | `eecbs` | +0.00% | 3.73% |
| random-64-64-20.map | 400 | `tv1_pibt` | +30.03% | 45.00% |
| random-64-64-20.map | 400 | `tv2_lacam` | +32.20% | 47.41% |
| random-64-64-20.map | 400 | `lacam3_lacam_star_t10` | +4.01% | 15.98% |
| random-64-64-20.map | 400 | `eecbs` | +0.00% | 11.51% |

### 3.4 exp3_gap (time limit 10 s) — gap vs `eecbs_w10`

| Map | N | Solver | Mean Gap (%) vs Reference | Mean Gap (%) vs Lower Bound |
|---|---:|---|---:|---:|
| random-32-32-10.map | 10 | `tv1_pibt` | +0.40% | 0.40% |
| random-32-32-10.map | 10 | `tv2_lacam` | +0.92% | 0.92% |
| random-32-32-10.map | 10 | `eecbs_w10` | +0.00% | 0.00% |
| random-32-32-10.map | 20 | `tv1_pibt` | +4.14% | 4.36% |
| random-32-32-10.map | 20 | `tv2_lacam` | +4.48% | 4.70% |
| random-32-32-10.map | 20 | `eecbs_w10` | +0.00% | 0.21% |
| random-32-32-10.map | 40 | `tv1_pibt` | +9.95% | 10.06% |
| random-32-32-10.map | 40 | `tv2_lacam` | +9.83% | 9.95% |
| random-32-32-10.map | 40 | `eecbs_w10` | +0.00% | 0.11% |
| room-64-64-8.map | 10 | `tv1_pibt` | +0.42% | 0.85% |
| room-64-64-8.map | 10 | `tv2_lacam` | +0.42% | 0.85% |
| room-64-64-8.map | 10 | `eecbs_w10` | +0.00% | 0.43% |
| room-64-64-8.map | 20 | `tv1_pibt` | +2.55% | 3.63% |
| room-64-64-8.map | 20 | `tv2_lacam` | +2.68% | 3.76% |
| room-64-64-8.map | 20 | `eecbs_w10` | +0.00% | 1.05% |
| room-64-64-8.map | 40 | `tv1_pibt` | +4.65% | 6.48% |
| room-64-64-8.map | 40 | `tv2_lacam` | +4.64% | 6.47% |
| room-64-64-8.map | 40 | `eecbs_w10` | +0.00% | 1.74% |

## 4. Statistical Comparison (two-sided Mann–Whitney U, α = 0.05)

| Experiment | Map | N | Metric | Solver A | Solver B | $n_A / n_B$ | $p$-value | Significant |
|---|---:|---:|---|---|---|---:|---:|:---:|
| exp2_ablation | random-32-32-20.map | 100 | `sum_of_costs` | `tv1_pibt` | `tv1_pibt_swap_off` | 30/4 | 1.5648e-01 | No |
| exp2_ablation | random-32-32-20.map | 100 | `makespan` | `tv1_pibt` | `tv1_pibt_swap_off` | 30/4 | 7.4124e-01 | No |
| exp2_ablation | random-32-32-20.map | 100 | `runtime_ms` | `tv1_pibt` | `tv1_pibt_swap_off` | 30/4 | 8.1429e-03 | Yes |
| exp1_scalability | empty-48-48.map | 100 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/30 | 1.2108e-12 | Yes |
| exp1_scalability | empty-48-48.map | 100 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 1.2108e-12 | Yes |
| exp1_scalability | empty-48-48.map | 200 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/30 | 1.4049e-11 | Yes |
| exp1_scalability | empty-48-48.map | 200 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 1.4021e-11 | Yes |
| exp1_scalability | empty-48-48.map | 400 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/30 | 3.0199e-11 | Yes |
| exp1_scalability | empty-48-48.map | 400 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 3.0180e-11 | Yes |
| exp1_scalability | empty-48-48.map | 600 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/30 | 3.0199e-11 | Yes |
| exp1_scalability | empty-48-48.map | 600 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 3.0180e-11 | Yes |
| exp1_scalability | empty-48-48.map | 800 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/27 | 1.0146e-10 | Yes |
| exp1_scalability | empty-48-48.map | 800 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 3.0199e-11 | Yes |
| exp1_scalability | empty-48-48.map | 1000 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/12 | 5.8020e-07 | Yes |
| exp1_scalability | empty-48-48.map | 1000 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 3.0199e-11 | Yes |
| exp1_scalability | random-64-64-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/30 | 1.2098e-12 | Yes |
| exp1_scalability | random-64-64-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 1.2118e-12 | Yes |
| exp1_scalability | random-64-64-20.map | 200 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/30 | 2.1878e-11 | Yes |
| exp1_scalability | random-64-64-20.map | 200 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 2.1906e-11 | Yes |
| exp1_scalability | random-64-64-20.map | 400 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/8 | 1.8752e-05 | Yes |
| exp1_scalability | random-64-64-20.map | 400 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 3.0161e-11 | Yes |
| exp1_scalability | random-64-64-20.map | 600 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/4 | 1.4694e-03 | Yes |
| exp1_scalability | random-64-64-20.map | 600 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 3.0142e-11 | Yes |
| exp1_scalability | random-64-64-20.map | 800 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/2 | 4.0323e-03 | Yes |
| exp1_scalability | random-64-64-20.map | 800 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 3.0199e-11 | Yes |
| exp1_scalability | random-64-64-20.map | 1000 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv2_lacam` | 30/30 | 3.0199e-11 | Yes |
| exp2_ablation | random-32-32-20.map | 50 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/30 | 2.9394e-11 | Yes |
| exp2_ablation | random-32-32-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt` | 30/30 | 2.9972e-11 | Yes |
| exp2_ablation | random-32-32-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star_t10` | `tv1_pibt_swap_off` | 30/4 | 1.4571e-03 | Yes |

## 5. Lifelong MAPD (exp4 — warehouse)

Actual attempts: 150; aggregate measured subprocess wall time: 59.383 s (excludes build/analysis).

| Solver | Attempts | Completed and validated |
|---|---:|---:|
| `pibt2_mapd_pibt` | 50 | 50 |
| `pibt2_mapd_tp` | 50 | 50 |
| `tv3_lifelong` | 50 | 50 |

Metric summaries below include completed, validated runs only.

| Map | N | Solver | Runs | Validated | Tasks Finished (Med ± IQR) | Service Time (steps/task) | Throughput (tasks/step) | Runtime (ms) | Peak Mem (MB) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| warehouse.map | 10 | `pibt2_mapd_pibt` | 10 | 100% | 229.5 ± 14.2 | 102.60 ± 7.78 | 0.4590 ± 0.0285 | 2.0 ± 5.5 | 6.8 ± 0.1 |
| warehouse.map | 10 | `pibt2_mapd_tp` | 10 | 100% | 219.5 ± 7.2 | 116.44 ± 5.80 | 0.4390 ± 0.0145 | 32.5 ± 56.5 | 8.7 ± 0.8 |
| warehouse.map | 10 | `tv3_lifelong` | 10 | 100% | 229.0 ± 7.5 | 109.13 ± 4.03 | 0.4580 ± 0.0150 | 26.8 ± 24.3 | 6.2 ± 0.0 |
| warehouse.map | 20 | `pibt2_mapd_pibt` | 10 | 100% | 404.0 ± 12.5 | 58.74 ± 2.97 | 0.8080 ± 0.0250 | 3.5 ± 4.8 | 6.9 ± 0.0 |
| warehouse.map | 20 | `pibt2_mapd_tp` | 10 | 100% | 376.5 ± 14.2 | 73.04 ± 2.41 | 0.7530 ± 0.0285 | 169.0 ± 126.2 | 10.8 ± 3.1 |
| warehouse.map | 20 | `tv3_lifelong` | 10 | 100% | 401.5 ± 9.5 | 61.94 ± 2.74 | 0.8030 ± 0.0190 | 31.7 ± 7.9 | 7.1 ± 0.0 |
| warehouse.map | 30 | `pibt2_mapd_pibt` | 10 | 100% | 469.0 ± 2.8 | 32.10 ± 1.60 | 0.9380 ± 0.0055 | 4.0 ± 0.0 | 7.1 ± 0.1 |
| warehouse.map | 30 | `pibt2_mapd_tp` | 10 | 100% | 451.5 ± 10.5 | 46.02 ± 2.85 | 0.9030 ± 0.0210 | 307.0 ± 77.2 | 13.3 ± 2.3 |
| warehouse.map | 30 | `tv3_lifelong` | 10 | 100% | 469.5 ± 4.5 | 32.75 ± 1.94 | 0.9390 ± 0.0090 | 25.3 ± 5.5 | 8.0 ± 0.0 |
| warehouse.map | 40 | `pibt2_mapd_pibt` | 10 | 100% | 476.5 ± 4.5 | 25.97 ± 1.39 | 0.9530 ± 0.0090 | 5.0 ± 0.0 | 7.2 ± 0.1 |
| warehouse.map | 40 | `pibt2_mapd_tp` | 10 | 100% | 453.5 ± 3.8 | 46.12 ± 1.38 | 0.9070 ± 0.0075 | 633.0 ± 269.8 | 15.2 ± 5.9 |
| warehouse.map | 40 | `tv3_lifelong` | 10 | 100% | 474.0 ± 5.5 | 26.76 ± 0.62 | 0.9480 ± 0.0110 | 22.8 ± 4.5 | 8.9 ± 0.0 |
| warehouse.map | 50 | `pibt2_mapd_pibt` | 10 | 100% | 476.0 ± 1.8 | 24.61 ± 0.56 | 0.9520 ± 0.0035 | 6.0 ± 1.0 | 7.2 ± 0.2 |
| warehouse.map | 50 | `pibt2_mapd_tp` | 10 | 100% | 451.5 ± 8.0 | 47.20 ± 1.15 | 0.9030 ± 0.0160 | 602.0 ± 77.5 | 15.7 ± 1.8 |
| warehouse.map | 50 | `tv3_lifelong` | 10 | 100% | 477.0 ± 3.0 | 24.93 ± 0.74 | 0.9540 ± 0.0060 | 26.2 ± 3.5 | 9.8 ± 0.0 |

### 5.1 Statistical Test (two-sided Mann–Whitney U, α = 0.05: `tv3_lifelong` vs `pibt2_mapd_tp`)

| Map | N | Metric | A Median | B Median | $p$-value | Significant |
|---|---:|---|---:|---:|---:|:---:|
| warehouse.map | 10 | `throughput` | 0.4580 | 0.4390 | 3.0829e-02 | Yes |
| warehouse.map | 10 | `service_time` | 109.13 | 116.44 | 1.7257e-02 | Yes |
| warehouse.map | 10 | `runtime_ms` | 26.81 | 32.50 | 3.4434e-01 | No |
| warehouse.map | 20 | `throughput` | 0.8030 | 0.7530 | 2.0986e-04 | Yes |
| warehouse.map | 20 | `service_time` | 61.94 | 73.04 | 1.8267e-04 | Yes |
| warehouse.map | 20 | `runtime_ms` | 31.67 | 169.00 | 1.8165e-04 | Yes |
| warehouse.map | 30 | `throughput` | 0.9390 | 0.9030 | 3.2306e-04 | Yes |
| warehouse.map | 30 | `service_time` | 32.75 | 46.02 | 1.8267e-04 | Yes |
| warehouse.map | 30 | `runtime_ms` | 25.28 | 307.00 | 1.8267e-04 | Yes |
| warehouse.map | 40 | `throughput` | 0.9480 | 0.9070 | 1.7962e-04 | Yes |
| warehouse.map | 40 | `service_time` | 26.76 | 46.12 | 1.8267e-04 | Yes |
| warehouse.map | 40 | `runtime_ms` | 22.78 | 633.00 | 1.8267e-04 | Yes |
| warehouse.map | 50 | `throughput` | 0.9540 | 0.9030 | 1.7562e-04 | Yes |
| warehouse.map | 50 | `service_time` | 24.93 | 47.20 | 1.8267e-04 | Yes |
| warehouse.map | 50 | `runtime_ms` | 26.21 | 602.00 | 1.8165e-04 | Yes |

### 5.1 Statistical Test (two-sided Mann–Whitney U, α = 0.05: `tv3_lifelong` vs `pibt2_mapd_pibt`)

| Map | N | Metric | A Median | B Median | $p$-value | Significant |
|---|---:|---|---:|---:|---:|:---:|
| warehouse.map | 10 | `throughput` | 0.4580 | 0.4590 | 7.0514e-01 | No |
| warehouse.map | 10 | `service_time` | 109.13 | 102.60 | 3.2984e-04 | Yes |
| warehouse.map | 10 | `runtime_ms` | 26.81 | 2.00 | 2.6842e-03 | Yes |
| warehouse.map | 20 | `throughput` | 0.8030 | 0.8080 | 2.4026e-01 | No |
| warehouse.map | 20 | `service_time` | 61.94 | 58.74 | 6.4022e-02 | No |
| warehouse.map | 20 | `runtime_ms` | 31.67 | 3.50 | 1.6305e-04 | Yes |
| warehouse.map | 30 | `throughput` | 0.9390 | 0.9380 | 8.7901e-01 | No |
| warehouse.map | 30 | `service_time` | 32.75 | 32.10 | 1.8588e-01 | No |
| warehouse.map | 30 | `runtime_ms` | 25.28 | 4.00 | 1.4851e-04 | Yes |
| warehouse.map | 40 | `throughput` | 0.9480 | 0.9530 | 1.1856e-01 | No |
| warehouse.map | 40 | `service_time` | 26.76 | 25.97 | 4.5155e-02 | Yes |
| warehouse.map | 40 | `runtime_ms` | 22.78 | 5.00 | 1.4764e-04 | Yes |
| warehouse.map | 50 | `throughput` | 0.9540 | 0.9520 | 3.7292e-01 | No |
| warehouse.map | 50 | `service_time` | 24.93 | 24.61 | 2.1134e-02 | Yes |
| warehouse.map | 50 | `runtime_ms` | 26.21 | 6.00 | 1.6305e-04 | Yes |

### 5.1 Statistical Test (two-sided Mann–Whitney U, α = 0.05: `pibt2_mapd_pibt` vs `pibt2_mapd_tp`)

| Map | N | Metric | A Median | B Median | $p$-value | Significant |
|---|---:|---|---:|---:|---:|:---:|
| warehouse.map | 10 | `throughput` | 0.4590 | 0.4390 | 1.0080e-02 | Yes |
| warehouse.map | 10 | `service_time` | 102.60 | 116.44 | 1.8267e-04 | Yes |
| warehouse.map | 10 | `runtime_ms` | 2.00 | 32.50 | 2.6642e-03 | Yes |
| warehouse.map | 20 | `throughput` | 0.8080 | 0.7530 | 1.8063e-04 | Yes |
| warehouse.map | 20 | `service_time` | 58.74 | 73.04 | 1.8267e-04 | Yes |
| warehouse.map | 20 | `runtime_ms` | 3.50 | 169.00 | 1.6211e-04 | Yes |
| warehouse.map | 30 | `throughput` | 0.9380 | 0.9030 | 2.3697e-04 | Yes |
| warehouse.map | 30 | `service_time` | 32.10 | 46.02 | 1.8267e-04 | Yes |
| warehouse.map | 30 | `runtime_ms` | 4.00 | 307.00 | 1.4851e-04 | Yes |
| warehouse.map | 40 | `throughput` | 0.9530 | 0.9070 | 1.7661e-04 | Yes |
| warehouse.map | 40 | `service_time` | 25.97 | 46.12 | 1.8267e-04 | Yes |
| warehouse.map | 40 | `runtime_ms` | 5.00 | 633.00 | 1.4764e-04 | Yes |
| warehouse.map | 50 | `throughput` | 0.9520 | 0.9030 | 1.6973e-04 | Yes |
| warehouse.map | 50 | `service_time` | 24.61 | 47.20 | 1.8267e-04 | Yes |
| warehouse.map | 50 | `runtime_ms` | 6.00 | 602.00 | 1.6211e-04 | Yes |

## 6. Generated Plots (`benchmarks/results/plots/`)

- `anytime_convergence.png`
- `lifelong_throughput.png`
- `runtime_loglog_exp1_scalability__empty-48-48.png`
- `runtime_loglog_exp1_scalability__random-64-64-20.png`
- `runtime_loglog_exp2_ablation__random-32-32-20.png`
- `runtime_loglog_exp2_sensitivity__random-32-32-20.png`
- `runtime_loglog_exp3_gap__random-32-32-10.png`
- `runtime_loglog_exp3_gap__room-64-64-8.png`
- `suboptimality_exp1_scalability__empty-48-48.png`
- `suboptimality_exp1_scalability__random-64-64-20.png`
- `suboptimality_exp2_ablation__random-32-32-20.png`
- `suboptimality_exp2_sensitivity__random-32-32-20.png`
- `suboptimality_exp3_gap__random-32-32-10.png`
- `suboptimality_exp3_gap__room-64-64-8.png`
- `success_rate_exp1_scalability__empty-48-48.png`
- `success_rate_exp1_scalability__random-64-64-20.png`
- `success_rate_exp2_ablation__random-32-32-20.png`
- `success_rate_exp2_sensitivity__random-32-32-20.png`
- `success_rate_exp3_gap__random-32-32-10.png`
- `success_rate_exp3_gap__room-64-64-8.png`
