# Topic 10 MAPF Benchmark Analysis Report

Total records analyzed: **812** (712 One-Shot MAPF, 100 Lifelong MAPD)

## 1. One-Shot MAPF Metrics (Median ± IQR across seeds, grouped by Experiment)

### 1.1 Exp 1: Large-Scale Scalability (`N = 100..1,000`, `time_limit = 1s`, MovingAI Maps + EECBS Baseline)

| Map | N | Solver | Seeds | Validated | Success Rate | Init Time (ms) | Total Time (ms) | SoC (Med ± IQR) | Makespan (Med ± IQR) | Suboptimality (SoC/LB) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| empty-48-48.map | 100 | `pibt2_pibt` | 5 | 100% | 100.0% | 2.0 ± 0.0 | 2.0 ± 0.0 | 3447.0 ± 20.0 | 75.0 ± 0.0 | 1.079 ± 0.006 |
| empty-48-48.map | 100 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 3.0 ± 0.0 | 3.0 ± 0.0 | 3690.0 ± 74.0 | 75.0 ± 0.0 | 1.155 ± 0.023 |
| empty-48-48.map | 100 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 3.0 ± 0.0 | 3.0 ± 0.0 | 3690.0 ± 74.0 | 75.0 ± 0.0 | 1.155 ± 0.023 |
| empty-48-48.map | 100 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 20.0 ± 1.5 | 1019.0 ± 3.0 | 3236.0 ± 0.0 | 75.0 ± 0.0 | 1.013 ± 0.000 |
| empty-48-48.map | 100 | `eecbs` | 1 | 100% | 100.0% | 22.9 ± 0.0 | 22.9 ± 0.0 | 3212.0 ± 0.0 | 75.0 ± 0.0 | 1.005 ± 0.000 |
| empty-48-48.map | 200 | `pibt2_pibt` | 5 | 100% | 100.0% | 6.0 ± 2.0 | 6.0 ± 2.0 | 8074.0 ± 95.0 | 75.0 ± 0.0 | 1.254 ± 0.015 |
| empty-48-48.map | 200 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 7.0 ± 3.0 | 8.0 ± 3.0 | 8485.0 ± 37.0 | 75.0 ± 0.0 | 1.318 ± 0.006 |
| empty-48-48.map | 200 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 8.0 ± 1.0 | 8.0 ± 1.0 | 8485.0 ± 37.0 | 75.0 ± 0.0 | 1.318 ± 0.006 |
| empty-48-48.map | 200 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 43.0 ± 2.5 | 1007.0 ± 2.0 | 6567.0 ± 2.0 | 77.0 ± 1.0 | 1.020 ± 0.000 |
| empty-48-48.map | 200 | `eecbs` | 1 | 100% | 100.0% | 97.6 ± 0.0 | 97.6 ± 0.0 | 6528.0 ± 0.0 | 75.0 ± 0.0 | 1.014 ± 0.000 |
| empty-48-48.map | 400 | `pibt2_pibt` | 5 | 100% | 100.0% | 13.0 ± 2.0 | 13.0 ± 2.0 | 18018.0 ± 160.0 | 80.0 ± 0.0 | 1.408 ± 0.013 |
| empty-48-48.map | 400 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 16.0 ± 0.0 | 16.0 ± 1.0 | 19530.0 ± 97.0 | 80.0 ± 0.0 | 1.526 ± 0.008 |
| empty-48-48.map | 400 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 15.0 ± 2.0 | 16.0 ± 3.0 | 19530.0 ± 97.0 | 80.0 ± 0.0 | 1.526 ± 0.008 |
| empty-48-48.map | 400 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 132.0 ± 8.0 | 1006.0 ± 0.5 | 13497.0 ± 68.5 | 80.0 ± 1.5 | 1.055 ± 0.005 |
| empty-48-48.map | 400 | `eecbs` | 1 | 100% | 100.0% | 460.1 ± 0.0 | 460.1 ± 0.0 | 13341.0 ± 0.0 | 81.0 ± 0.0 | 1.043 ± 0.000 |
| empty-48-48.map | 600 | `pibt2_pibt` | 5 | 100% | 100.0% | 20.0 ± 1.0 | 20.0 ± 1.0 | 29993.0 ± 454.0 | 80.0 ± 3.0 | 1.580 ± 0.024 |
| empty-48-48.map | 600 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 24.0 ± 2.0 | 25.0 ± 3.0 | 31683.0 ± 91.0 | 80.0 ± 0.0 | 1.669 ± 0.005 |
| empty-48-48.map | 600 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 25.0 ± 2.0 | 26.0 ± 3.0 | 31683.0 ± 91.0 | 80.0 ± 0.0 | 1.669 ± 0.005 |
| empty-48-48.map | 600 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 362.0 ± 62.5 | 1006.0 ± 1.0 | 21259.0 ± 309.5 | 83.0 ± 0.5 | 1.120 ± 0.016 |
| empty-48-48.map | 600 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - |
| empty-48-48.map | 800 | `pibt2_pibt` | 5 | 100% | 100.0% | 30.0 ± 3.0 | 30.0 ± 3.0 | 45819.0 ± 536.0 | 84.0 ± 2.0 | 1.811 ± 0.021 |
| empty-48-48.map | 800 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 31.0 ± 4.0 | 31.0 ± 4.0 | 48538.0 ± 301.0 | 85.0 ± 4.0 | 1.918 ± 0.012 |
| empty-48-48.map | 800 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 37.0 ± 5.0 | 37.0 ± 4.0 | 48647.0 ± 356.0 | 85.0 ± 1.0 | 1.923 ± 0.014 |
| empty-48-48.map | 800 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 609.0 ± 72.0 | 1006.0 ± 1.0 | 37202.0 ± 395.5 | 95.0 ± 2.0 | 1.470 ± 0.016 |
| empty-48-48.map | 800 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - |
| empty-48-48.map | 1000 | `pibt2_pibt` | 5 | 100% | 60.0% | 42.0 ± 3.0 | 42.0 ± 3.0 | 66181.0 ± 1020.0 | 110.0 ± 3.0 | 2.067 ± 0.032 |
| empty-48-48.map | 1000 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 40.0 ± 5.0 | 41.0 ± 5.0 | 71494.0 ± 568.0 | 96.0 ± 4.0 | 2.233 ± 0.018 |
| empty-48-48.map | 1000 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 49.0 ± 5.0 | 49.0 ± 6.0 | 71570.0 ± 185.0 | 95.0 ± 2.0 | 2.235 ± 0.006 |
| empty-48-48.map | 1000 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 735.0 ± 23.0 | 1007.0 ± 0.0 | 57228.0 ± 518.0 | 97.0 ± 2.0 | 1.787 ± 0.016 |
| empty-48-48.map | 1000 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - |
| random-64-64-20.map | 100 | `pibt2_pibt` | 5 | 100% | 100.0% | 6.0 ± 1.0 | 6.0 ± 1.0 | 4828.0 ± 140.0 | 101.0 ± 0.0 | 1.164 ± 0.034 |
| random-64-64-20.map | 100 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 7.0 ± 3.0 | 7.0 ± 3.0 | 4960.0 ± 56.0 | 101.0 ± 0.0 | 1.196 ± 0.014 |
| random-64-64-20.map | 100 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 7.0 ± 0.0 | 7.0 ± 1.0 | 4982.0 ± 61.0 | 101.0 ± 0.0 | 1.201 ± 0.015 |
| random-64-64-20.map | 100 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 29.0 ± 5.5 | 1021.0 ± 1.0 | 4227.0 ± 0.0 | 101.0 ± 0.0 | 1.019 ± 0.000 |
| random-64-64-20.map | 100 | `eecbs` | 1 | 100% | 100.0% | 45.6 ± 0.0 | 45.6 ± 0.0 | 4194.0 ± 0.0 | 101.0 ± 0.0 | 1.011 ± 0.000 |
| random-64-64-20.map | 200 | `pibt2_pibt` | 5 | 100% | 100.0% | 16.0 ± 3.0 | 16.0 ± 3.0 | 10628.0 ± 66.0 | 112.0 ± 0.0 | 1.270 ± 0.008 |
| random-64-64-20.map | 200 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 17.0 ± 2.0 | 17.0 ± 2.0 | 11294.0 ± 256.0 | 112.0 ± 0.0 | 1.349 ± 0.031 |
| random-64-64-20.map | 200 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 18.0 ± 1.0 | 18.0 ± 0.0 | 11270.0 ± 115.0 | 112.0 ± 2.0 | 1.346 ± 0.014 |
| random-64-64-20.map | 200 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 65.0 ± 2.0 | 1007.0 ± 2.5 | 8731.0 ± 0.0 | 112.0 ± 0.0 | 1.043 ± 0.000 |
| random-64-64-20.map | 200 | `eecbs` | 1 | 100% | 100.0% | 354.8 ± 0.0 | 354.8 ± 0.0 | 8683.0 ± 0.0 | 113.0 ± 0.0 | 1.037 ± 0.000 |
| random-64-64-20.map | 400 | `pibt2_pibt` | 5 | 100% | 40.0% | 47.0 ± 4.0 | 47.0 ± 4.0 | 25211.5 ± 255.5 | 112.0 ± 0.0 | 1.454 ± 0.015 |
| random-64-64-20.map | 400 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 46.0 ± 13.0 | 47.0 ± 13.0 | 27168.0 ± 76.0 | 112.0 ± 3.0 | 1.567 ± 0.004 |
| random-64-64-20.map | 400 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 43.0 ± 14.0 | 44.0 ± 13.0 | 26974.0 ± 50.0 | 112.0 ± 0.0 | 1.555 ± 0.003 |
| random-64-64-20.map | 400 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 177.0 ± 10.0 | 1006.0 ± 1.0 | 20200.0 ± 184.5 | 117.0 ± 3.0 | 1.165 ± 0.011 |
| random-64-64-20.map | 400 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - |
| random-64-64-20.map | 600 | `pibt2_pibt` | 5 | 0% | 0.0% | - | - | - | - | - |
| random-64-64-20.map | 600 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 57.0 ± 5.0 | 58.0 ± 6.0 | 46065.0 ± 473.0 | 124.0 ± 7.0 | 1.771 ± 0.018 |
| random-64-64-20.map | 600 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 57.0 ± 2.0 | 58.0 ± 2.0 | 45467.0 ± 465.0 | 120.0 ± 5.0 | 1.748 ± 0.018 |
| random-64-64-20.map | 600 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 670.0 ± 216.5 | 1006.0 ± 0.5 | 35322.0 ± 388.5 | 120.0 ± 1.5 | 1.358 ± 0.015 |
| random-64-64-20.map | 600 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - |
| random-64-64-20.map | 800 | `pibt2_pibt` | 5 | 0% | 0.0% | - | - | - | - | - |
| random-64-64-20.map | 800 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 88.0 ± 24.0 | 91.0 ± 24.0 | 74384.0 ± 783.0 | 151.0 ± 7.0 | 2.102 ± 0.022 |
| random-64-64-20.map | 800 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 100.0 ± 1.0 | 101.0 ± 1.0 | 73847.0 ± 894.0 | 150.0 ± 7.0 | 2.087 ± 0.025 |
| random-64-64-20.map | 800 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 735.0 ± 21.0 | 1008.0 ± 1.0 | 59984.0 ± 197.5 | 125.0 ± 2.0 | 1.695 ± 0.006 |
| random-64-64-20.map | 800 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - |
| random-64-64-20.map | 1000 | `pibt2_pibt` | 5 | 0% | 0.0% | - | - | - | - | - |
| random-64-64-20.map | 1000 | `lacam3_lacam_noswap` | 5 | 100% | 100.0% | 115.0 ± 5.0 | 116.0 ± 6.0 | 113517.0 ± 2971.0 | 193.0 ± 9.0 | 2.556 ± 0.067 |
| random-64-64-20.map | 1000 | `lacam3_lacam_swap` | 5 | 100% | 100.0% | 113.0 ± 8.0 | 114.0 ± 7.0 | 110993.0 ± 3462.0 | 172.0 ± 18.0 | 2.499 ± 0.078 |
| random-64-64-20.map | 1000 | `lacam3_lacam_star` | 3 | 100% | 100.0% | 836.0 ± 37.0 | 1009.0 ± 1.0 | 88481.0 ± 630.5 | 134.0 ± 0.5 | 1.992 ± 0.014 |
| random-64-64-20.map | 1000 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - |

### 1.2 Exp 2: Bottleneck Ablation, 30-Seed Statistical Rigor & EECBS Gap (`random-32-32-20`, `time_limit = 1s`)

| Map | N | Solver | Seeds | Validated | Success Rate | Init Time (ms) | Total Time (ms) | SoC (Med ± IQR) | Makespan (Med ± IQR) | Suboptimality (SoC/LB) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| random-32-32-20.map | 20 | `pibt2_pibt` | 30 | 100% | 100.0% | 0.0 ± 0.0 | 0.0 ± 0.0 | 483.0 ± 19.0 | 48.0 ± 0.0 | 1.193 ± 0.047 |
| random-32-32-20.map | 20 | `lacam3_lacam_noswap` | 30 | 100% | 100.0% | 0.0 ± 0.0 | 0.0 ± 0.0 | 490.5 ± 19.2 | 48.0 ± 0.0 | 1.211 ± 0.048 |
| random-32-32-20.map | 20 | `lacam3_lacam_swap` | 30 | 100% | 100.0% | 0.0 ± 0.0 | 0.0 ± 0.0 | 490.5 ± 18.5 | 48.0 ± 0.0 | 1.211 ± 0.046 |
| random-32-32-20.map | 20 | `lacam3_lacam_star` | 30 | 100% | 100.0% | 1.0 ± 1.0 | 1114.0 ± 24.5 | 413.0 ± 0.0 | 48.0 ± 0.0 | 1.020 ± 0.000 |
| random-32-32-20.map | 20 | `eecbs` | 1 | 100% | 100.0% | 3.2 ± 0.0 | 3.2 ± 0.0 | 415.0 ± 0.0 | 48.0 ± 0.0 | 1.025 ± 0.000 |
| random-32-32-20.map | 50 | `pibt2_pibt` | 30 | 100% | 3.3% | 0.0 ± 0.0 | 0.0 ± 0.0 | 1349.0 ± 0.0 | 48.0 ± 0.0 | 1.247 ± 0.000 |
| random-32-32-20.map | 50 | `lacam3_lacam_noswap` | 30 | 100% | 100.0% | 1.0 ± 0.0 | 1.0 ± 0.0 | 1443.0 ± 74.0 | 49.5 ± 3.0 | 1.334 ± 0.068 |
| random-32-32-20.map | 50 | `lacam3_lacam_swap` | 30 | 100% | 100.0% | 1.0 ± 0.0 | 1.0 ± 0.0 | 1436.0 ± 56.2 | 48.0 ± 0.0 | 1.327 ± 0.052 |
| random-32-32-20.map | 50 | `lacam3_lacam_star` | 30 | 100% | 100.0% | 8.0 ± 2.5 | 1029.5 ± 6.5 | 1250.0 ± 5.0 | 51.0 ± 2.0 | 1.155 ± 0.005 |
| random-32-32-20.map | 50 | `eecbs` | 1 | 100% | 100.0% | 68.6 ± 0.0 | 68.6 ± 0.0 | 1174.0 ± 0.0 | 48.0 ± 0.0 | 1.085 ± 0.000 |
| random-32-32-20.map | 100 | `pibt2_pibt` | 30 | 100% | 3.3% | 2.0 ± 0.0 | 2.0 ± 0.0 | 3166.0 ± 0.0 | 54.0 ± 0.0 | 1.405 ± 0.000 |
| random-32-32-20.map | 100 | `lacam3_lacam_noswap` | 30 | 100% | 100.0% | 2.0 ± 0.0 | 2.0 ± 0.0 | 3225.5 ± 129.0 | 54.0 ± 7.5 | 1.432 ± 0.057 |
| random-32-32-20.map | 100 | `lacam3_lacam_swap` | 30 | 100% | 100.0% | 2.0 ± 0.0 | 2.0 ± 0.0 | 3198.0 ± 85.8 | 50.0 ± 3.8 | 1.419 ± 0.038 |
| random-32-32-20.map | 100 | `lacam3_lacam_star` | 30 | 100% | 100.0% | 19.5 ± 5.5 | 1017.5 ± 3.0 | 2642.0 ± 21.5 | 54.5 ± 2.0 | 1.173 ± 0.010 |
| random-32-32-20.map | 100 | `eecbs` | 1 | 100% | 100.0% | 122.2 ± 0.0 | 122.2 ± 0.0 | 2500.0 ± 0.0 | 52.0 ± 0.0 | 1.110 ± 0.000 |
| random-32-32-20.map | 200 | `pibt2_pibt` | 30 | 0% | 0.0% | - | - | - | - | - |
| random-32-32-20.map | 200 | `lacam3_lacam_noswap` | 30 | 100% | 100.0% | 8.5 ± 6.8 | 9.0 ± 5.8 | 8371.0 ± 432.0 | 80.0 ± 11.8 | 1.890 ± 0.098 |
| random-32-32-20.map | 200 | `lacam3_lacam_swap` | 30 | 100% | 100.0% | 5.0 ± 0.0 | 5.0 ± 1.0 | 8184.5 ± 386.2 | 66.5 ± 9.0 | 1.848 ± 0.087 |
| random-32-32-20.map | 200 | `lacam3_lacam_star` | 30 | 100% | 100.0% | 78.0 ± 45.8 | 1007.0 ± 4.0 | 6543.0 ± 125.0 | 59.5 ± 3.0 | 1.477 ± 0.028 |
| random-32-32-20.map | 200 | `eecbs` | 1 | 0% | 0.0% | - | - | - | - | - |

## 2. Log-Log Empirical Runtime Scaling ($T \propto N^\alpha$, Time-to-Initial-Solution)

| Experiment | Map | Solver | Empirical Exponent $\alpha$ | $R^2$ | Distinct $N$ |
|---|---|---|---:|---:|---:|
| exp1_scalability | empty-48-48.map | `eecbs` | 2.163 | 0.9996 | 3 |
| exp1_scalability | empty-48-48.map | `lacam3_lacam_noswap` | 1.106 | 0.9935 | 6 |
| exp1_scalability | empty-48-48.map | `lacam3_lacam_star` | 1.660 | 0.9851 | 6 |
| exp1_scalability | empty-48-48.map | `lacam3_lacam_swap` | 1.185 | 0.9973 | 6 |
| exp1_scalability | empty-48-48.map | `pibt2_pibt` | 1.276 | 0.9952 | 6 |
| exp1_scalability | random-64-64-20.map | `eecbs` | 2.959 | 1.0000 | 2 |
| exp1_scalability | random-64-64-20.map | `lacam3_lacam_noswap` | 1.210 | 0.9921 | 6 |
| exp1_scalability | random-64-64-20.map | `lacam3_lacam_star` | 1.587 | 0.9680 | 6 |
| exp1_scalability | random-64-64-20.map | `lacam3_lacam_swap` | 1.215 | 0.9930 | 6 |
| exp1_scalability | random-64-64-20.map | `pibt2_pibt` | 1.485 | 0.9993 | 3 |
| exp2_ablation_30seeds | random-32-32-20.map | `eecbs` | 2.321 | 0.9150 | 3 |
| exp2_ablation_30seeds | random-32-32-20.map | `lacam3_lacam_noswap` | 1.213 | 0.9328 | 4 |
| exp2_ablation_30seeds | random-32-32-20.map | `lacam3_lacam_star` | 1.847 | 0.9899 | 4 |
| exp2_ablation_30seeds | random-32-32-20.map | `lacam3_lacam_swap` | 0.991 | 0.9829 | 4 |
| exp2_ablation_30seeds | random-32-32-20.map | `pibt2_pibt` | 0.816 | 0.6779 | 3 |

## 3. Optimality Gap (%)

### 3.1 Gap (%) vs Coupled Bounded-Suboptimal Baseline `EECBS` ($w = 1.2$, Solved Instances)

| Experiment | Map | N | Solver | Mean Gap (%) vs EECBS | Mean Gap (%) vs Lower Bound |
|---|---|---:|---|---:|---:|
| exp1_scalability | empty-48-48.map | 100 | `pibt2_pibt` | +7.90% | 8.44% |
| exp1_scalability | empty-48-48.map | 100 | `lacam3_lacam_noswap` | +15.67% | 16.25% |
| exp1_scalability | empty-48-48.map | 100 | `lacam3_lacam_swap` | +15.67% | 16.25% |
| exp1_scalability | empty-48-48.map | 100 | `lacam3_lacam_star` | +0.75% | 1.25% |
| exp1_scalability | empty-48-48.map | 100 | `eecbs` | +0.00% | 0.50% |
| exp1_scalability | empty-48-48.map | 200 | `pibt2_pibt` | +23.15% | 24.85% |
| exp1_scalability | empty-48-48.map | 200 | `lacam3_lacam_noswap` | +30.18% | 31.98% |
| exp1_scalability | empty-48-48.map | 200 | `lacam3_lacam_swap` | +30.18% | 31.98% |
| exp1_scalability | empty-48-48.map | 200 | `lacam3_lacam_star` | +0.60% | 1.99% |
| exp1_scalability | empty-48-48.map | 200 | `eecbs` | +0.00% | 1.38% |
| exp1_scalability | empty-48-48.map | 400 | `pibt2_pibt` | +36.08% | 41.89% |
| exp1_scalability | empty-48-48.map | 400 | `lacam3_lacam_noswap` | +45.95% | 52.18% |
| exp1_scalability | empty-48-48.map | 400 | `lacam3_lacam_swap` | +45.95% | 52.18% |
| exp1_scalability | empty-48-48.map | 400 | `lacam3_lacam_star` | +1.15% | 5.47% |
| exp1_scalability | empty-48-48.map | 400 | `eecbs` | +0.00% | 4.27% |
| exp1_scalability | random-64-64-20.map | 100 | `pibt2_pibt` | +15.07% | 16.38% |
| exp1_scalability | random-64-64-20.map | 100 | `lacam3_lacam_noswap` | +17.84% | 19.17% |
| exp1_scalability | random-64-64-20.map | 100 | `lacam3_lacam_swap` | +17.96% | 19.30% |
| exp1_scalability | random-64-64-20.map | 100 | `lacam3_lacam_star` | +0.79% | 1.93% |
| exp1_scalability | random-64-64-20.map | 100 | `eecbs` | +0.00% | 1.13% |
| exp1_scalability | random-64-64-20.map | 200 | `pibt2_pibt` | +22.27% | 26.83% |
| exp1_scalability | random-64-64-20.map | 200 | `lacam3_lacam_noswap` | +29.03% | 33.84% |
| exp1_scalability | random-64-64-20.map | 200 | `lacam3_lacam_swap` | +29.29% | 34.11% |
| exp1_scalability | random-64-64-20.map | 200 | `lacam3_lacam_star` | +0.55% | 4.30% |
| exp1_scalability | random-64-64-20.map | 200 | `eecbs` | +0.00% | 3.73% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `pibt2_pibt` | +15.76% | 18.62% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `lacam3_lacam_noswap` | +18.67% | 21.60% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `lacam3_lacam_swap` | +18.67% | 21.60% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `lacam3_lacam_star` | +0.04% | 2.51% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `eecbs` | +0.00% | 2.47% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `pibt2_pibt` | +14.91% | 24.68% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `lacam3_lacam_noswap` | +23.86% | 34.39% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `lacam3_lacam_swap` | +22.75% | 33.19% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `lacam3_lacam_star` | +6.46% | 15.51% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `eecbs` | +0.00% | 8.50% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `pibt2_pibt` | +26.64% | 40.52% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `lacam3_lacam_noswap` | +29.49% | 43.69% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `lacam3_lacam_swap` | +27.59% | 41.57% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `lacam3_lacam_star` | +5.66% | 17.24% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `eecbs` | +0.00% | 10.96% |

### 3.2 Relative Suboptimality Gap (%) vs `lacam3_lacam_star` & Lower Bound (All Scales)

| Experiment | Map | N | Solver | Mean Gap (%) vs LaCAM* | Mean Gap (%) vs Lower Bound |
|---|---|---:|---|---:|---:|
| exp1_scalability | empty-48-48.map | 100 | `pibt2_pibt` | +7.10% | 8.44% |
| exp1_scalability | empty-48-48.map | 100 | `lacam3_lacam_noswap` | +14.81% | 16.25% |
| exp1_scalability | empty-48-48.map | 100 | `lacam3_lacam_swap` | +14.81% | 16.25% |
| exp1_scalability | empty-48-48.map | 100 | `lacam3_lacam_star` | +0.00% | 1.25% |
| exp1_scalability | empty-48-48.map | 100 | `eecbs` | -0.74% | 0.50% |
| exp1_scalability | empty-48-48.map | 200 | `pibt2_pibt` | +22.42% | 24.85% |
| exp1_scalability | empty-48-48.map | 200 | `lacam3_lacam_noswap` | +29.41% | 31.98% |
| exp1_scalability | empty-48-48.map | 200 | `lacam3_lacam_swap` | +29.41% | 31.98% |
| exp1_scalability | empty-48-48.map | 200 | `lacam3_lacam_star` | +0.00% | 1.99% |
| exp1_scalability | empty-48-48.map | 200 | `eecbs` | -0.59% | 1.38% |
| exp1_scalability | empty-48-48.map | 400 | `pibt2_pibt` | +34.51% | 41.89% |
| exp1_scalability | empty-48-48.map | 400 | `lacam3_lacam_noswap` | +44.26% | 52.18% |
| exp1_scalability | empty-48-48.map | 400 | `lacam3_lacam_swap` | +44.26% | 52.18% |
| exp1_scalability | empty-48-48.map | 400 | `lacam3_lacam_star` | -0.02% | 5.47% |
| exp1_scalability | empty-48-48.map | 400 | `eecbs` | -1.16% | 4.27% |
| exp1_scalability | empty-48-48.map | 600 | `pibt2_pibt` | +40.23% | 57.02% |
| exp1_scalability | empty-48-48.map | 600 | `lacam3_lacam_noswap` | +48.99% | 66.82% |
| exp1_scalability | empty-48-48.map | 600 | `lacam3_lacam_swap` | +48.99% | 66.82% |
| exp1_scalability | empty-48-48.map | 600 | `lacam3_lacam_star` | +0.46% | 12.49% |
| exp1_scalability | empty-48-48.map | 800 | `pibt2_pibt` | +22.57% | 80.23% |
| exp1_scalability | empty-48-48.map | 800 | `lacam3_lacam_noswap` | +30.71% | 92.20% |
| exp1_scalability | empty-48-48.map | 800 | `lacam3_lacam_swap` | +30.82% | 92.37% |
| exp1_scalability | empty-48-48.map | 800 | `lacam3_lacam_star` | -0.20% | 46.75% |
| exp1_scalability | empty-48-48.map | 1000 | `pibt2_pibt` | +15.57% | 106.53% |
| exp1_scalability | empty-48-48.map | 1000 | `lacam3_lacam_noswap` | +24.66% | 122.77% |
| exp1_scalability | empty-48-48.map | 1000 | `lacam3_lacam_swap` | +25.07% | 123.51% |
| exp1_scalability | empty-48-48.map | 1000 | `lacam3_lacam_star` | +0.57% | 79.72% |
| exp1_scalability | random-64-64-20.map | 100 | `pibt2_pibt` | +14.18% | 16.38% |
| exp1_scalability | random-64-64-20.map | 100 | `lacam3_lacam_noswap` | +16.92% | 19.17% |
| exp1_scalability | random-64-64-20.map | 100 | `lacam3_lacam_swap` | +17.04% | 19.30% |
| exp1_scalability | random-64-64-20.map | 100 | `lacam3_lacam_star` | +0.00% | 1.93% |
| exp1_scalability | random-64-64-20.map | 100 | `eecbs` | -0.78% | 1.13% |
| exp1_scalability | random-64-64-20.map | 200 | `pibt2_pibt` | +21.60% | 26.83% |
| exp1_scalability | random-64-64-20.map | 200 | `lacam3_lacam_noswap` | +28.32% | 33.84% |
| exp1_scalability | random-64-64-20.map | 200 | `lacam3_lacam_swap` | +28.58% | 34.11% |
| exp1_scalability | random-64-64-20.map | 200 | `lacam3_lacam_star` | +0.00% | 4.30% |
| exp1_scalability | random-64-64-20.map | 200 | `eecbs` | -0.55% | 3.73% |
| exp1_scalability | random-64-64-20.map | 400 | `pibt2_pibt` | +24.81% | 45.37% |
| exp1_scalability | random-64-64-20.map | 400 | `lacam3_lacam_noswap` | +34.61% | 56.78% |
| exp1_scalability | random-64-64-20.map | 400 | `lacam3_lacam_swap` | +33.46% | 55.44% |
| exp1_scalability | random-64-64-20.map | 400 | `lacam3_lacam_star` | -0.14% | 16.31% |
| exp1_scalability | random-64-64-20.map | 600 | `lacam3_lacam_noswap` | +29.98% | 76.49% |
| exp1_scalability | random-64-64-20.map | 600 | `lacam3_lacam_swap` | +29.43% | 75.74% |
| exp1_scalability | random-64-64-20.map | 600 | `lacam3_lacam_star` | +0.47% | 36.42% |
| exp1_scalability | random-64-64-20.map | 800 | `lacam3_lacam_noswap` | +24.58% | 111.23% |
| exp1_scalability | random-64-64-20.map | 800 | `lacam3_lacam_swap` | +23.78% | 109.86% |
| exp1_scalability | random-64-64-20.map | 800 | `lacam3_lacam_star` | -0.20% | 69.20% |
| exp1_scalability | random-64-64-20.map | 1000 | `lacam3_lacam_noswap` | +27.16% | 153.36% |
| exp1_scalability | random-64-64-20.map | 1000 | `lacam3_lacam_swap` | +26.04% | 151.12% |
| exp1_scalability | random-64-64-20.map | 1000 | `lacam3_lacam_star` | +0.41% | 100.05% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `pibt2_pibt` | +16.32% | 18.62% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `lacam3_lacam_noswap` | +19.25% | 21.60% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `lacam3_lacam_swap` | +19.24% | 21.60% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `lacam3_lacam_star` | +0.52% | 2.51% |
| exp2_ablation_30seeds | random-32-32-20.map | 20 | `eecbs` | +0.48% | 2.47% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `pibt2_pibt` | +7.92% | 24.68% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `lacam3_lacam_noswap` | +16.33% | 34.39% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `lacam3_lacam_swap` | +15.29% | 33.19% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `lacam3_lacam_star` | -0.01% | 15.51% |
| exp2_ablation_30seeds | random-32-32-20.map | 50 | `eecbs` | -6.08% | 8.50% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `pibt2_pibt` | +19.83% | 40.52% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `lacam3_lacam_noswap` | +22.53% | 43.69% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `lacam3_lacam_swap` | +20.73% | 41.57% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `lacam3_lacam_star` | -0.02% | 17.24% |
| exp2_ablation_30seeds | random-32-32-20.map | 100 | `eecbs` | -5.37% | 10.96% |
| exp2_ablation_30seeds | random-32-32-20.map | 200 | `lacam3_lacam_noswap` | +27.43% | 88.26% |
| exp2_ablation_30seeds | random-32-32-20.map | 200 | `lacam3_lacam_swap` | +25.41% | 85.27% |
| exp2_ablation_30seeds | random-32-32-20.map | 200 | `lacam3_lacam_star` | -0.29% | 47.30% |

## 4. Statistical Comparison (Two-sided Mann–Whitney U Test)

### 4.1 `exp1_scalability` — Key Pairwise Comparisons (`sum_of_costs` & Swap `makespan`)

| Map | N | Metric | Solver A | Solver B | $n_A / n_B$ | $p$-value | Significant ($p < 0.05$) |
|---|---:|---|---|---|---:|---:|:---:|
| empty-48-48.map | 100 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/5 | 3.2473e-02 | Yes |
| empty-48-48.map | 100 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.2473e-02 | Yes |
| empty-48-48.map | 100 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.2473e-02 | Yes |
| empty-48-48.map | 200 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 200 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 200 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 400 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/5 | 3.5770e-02 | Yes |
| empty-48-48.map | 400 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 400 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 600 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 600 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 600 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 800 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 800 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 800 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 1000 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/3 | 8.0856e-02 | No |
| empty-48-48.map | 1000 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| empty-48-48.map | 1000 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |
| random-64-64-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/5 | 3.2473e-02 | Yes |
| random-64-64-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.2473e-02 | Yes |
| random-64-64-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.2473e-02 | Yes |
| random-64-64-20.map | 200 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/5 | 3.2473e-02 | Yes |
| random-64-64-20.map | 200 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.2473e-02 | Yes |
| random-64-64-20.map | 200 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.1395e-02 | Yes |
| random-64-64-20.map | 400 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 3/2 | 1.4891e-01 | No |
| random-64-64-20.map | 400 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| random-64-64-20.map | 400 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |
| random-64-64-20.map | 600 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| random-64-64-20.map | 600 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |
| random-64-64-20.map | 800 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| random-64-64-20.map | 800 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |
| random-64-64-20.map | 1000 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 3/5 | 3.6888e-02 | Yes |
| random-64-64-20.map | 1000 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 3/5 | 3.6888e-02 | Yes |

### 4.2 `exp2_ablation_30seeds` — Key Pairwise Comparisons (`sum_of_costs` & Swap `makespan`)

| Map | N | Metric | Solver A | Solver B | $n_A / n_B$ | $p$-value | Significant ($p < 0.05$) |
|---|---:|---|---|---|---:|---:|:---:|
| random-32-32-20.map | 20 | `sum_of_costs` | `lacam3_lacam_star` | `pibt2_pibt` | 30/30 | 5.1212e-12 | Yes |
| random-32-32-20.map | 20 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 30/30 | 5.1249e-12 | Yes |
| random-32-32-20.map | 20 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 30/30 | 5.1249e-12 | Yes |
| random-32-32-20.map | 20 | `sum_of_costs` | `lacam3_lacam_noswap` | `lacam3_lacam_swap` | 30/30 | 1.0000e+00 | No |
| random-32-32-20.map | 20 | `makespan` | `lacam3_lacam_noswap` | `lacam3_lacam_swap` | 30/30 | 1.0000e+00 | No |
| random-32-32-20.map | 20 | `sum_of_costs` | `pibt2_pibt` | `lacam3_lacam_swap` | 30/30 | 6.7906e-03 | Yes |
| random-32-32-20.map | 20 | `makespan` | `pibt2_pibt` | `lacam3_lacam_swap` | 30/30 | 1.0000e+00 | No |
| random-32-32-20.map | 50 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 30/30 | 2.5222e-11 | Yes |
| random-32-32-20.map | 50 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 30/30 | 2.5190e-11 | Yes |
| random-32-32-20.map | 50 | `sum_of_costs` | `lacam3_lacam_noswap` | `lacam3_lacam_swap` | 30/30 | 4.2017e-01 | No |
| random-32-32-20.map | 50 | `makespan` | `lacam3_lacam_noswap` | `lacam3_lacam_swap` | 30/30 | 9.7345e-05 | Yes |
| random-32-32-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 30/30 | 2.9860e-11 | Yes |
| random-32-32-20.map | 100 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 30/30 | 2.9860e-11 | Yes |
| random-32-32-20.map | 100 | `sum_of_costs` | `lacam3_lacam_noswap` | `lacam3_lacam_swap` | 30/30 | 5.1845e-02 | No |
| random-32-32-20.map | 100 | `makespan` | `lacam3_lacam_noswap` | `lacam3_lacam_swap` | 30/30 | 6.3285e-03 | Yes |
| random-32-32-20.map | 200 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_noswap` | 30/30 | 3.0123e-11 | Yes |
| random-32-32-20.map | 200 | `sum_of_costs` | `lacam3_lacam_star` | `lacam3_lacam_swap` | 30/30 | 3.0142e-11 | Yes |
| random-32-32-20.map | 200 | `sum_of_costs` | `lacam3_lacam_noswap` | `lacam3_lacam_swap` | 30/30 | 9.4784e-02 | No |
| random-32-32-20.map | 200 | `makespan` | `lacam3_lacam_noswap` | `lacam3_lacam_swap` | 30/30 | 5.5164e-06 | Yes |

## 5. Lifelong MAPD (`external/pibt2/build/mapd` — `exp3_lifelong_mapd`)

| Map | N | Solver | Seeds | Validated | Success Rate | Tasks Finished (Med ± IQR) | Service Time steps/task (Med ± IQR) | Throughput tasks/step (Med ± IQR) | Runtime ms (Med ± IQR) |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| warehouse.map | 10 | `pibt2_mapd_pibt` | 10 | 100% | 100.0% | 229.5 ± 14.2 | 102.60 ± 7.78 | 0.4590 ± 0.0285 | 2.0 ± 1.5 |
| warehouse.map | 10 | `pibt2_mapd_tp` | 10 | 100% | 100.0% | 219.5 ± 7.2 | 116.44 ± 5.80 | 0.4390 ± 0.0145 | 42.0 ± 16.5 |
| warehouse.map | 20 | `pibt2_mapd_pibt` | 10 | 100% | 100.0% | 404.0 ± 12.5 | 58.74 ± 2.97 | 0.8080 ± 0.0250 | 3.0 ± 3.5 |
| warehouse.map | 20 | `pibt2_mapd_tp` | 10 | 100% | 100.0% | 376.5 ± 14.2 | 73.04 ± 2.41 | 0.7530 ± 0.0285 | 189.0 ± 89.8 |
| warehouse.map | 30 | `pibt2_mapd_pibt` | 10 | 100% | 100.0% | 469.0 ± 2.8 | 32.10 ± 1.60 | 0.9380 ± 0.0055 | 3.0 ± 0.8 |
| warehouse.map | 30 | `pibt2_mapd_tp` | 10 | 100% | 100.0% | 451.5 ± 10.5 | 46.02 ± 2.85 | 0.9030 ± 0.0210 | 302.0 ± 228.8 |
| warehouse.map | 40 | `pibt2_mapd_pibt` | 10 | 100% | 100.0% | 476.5 ± 4.5 | 25.97 ± 1.39 | 0.9530 ± 0.0090 | 4.0 ± 0.8 |
| warehouse.map | 40 | `pibt2_mapd_tp` | 10 | 100% | 100.0% | 453.5 ± 3.8 | 46.12 ± 1.38 | 0.9070 ± 0.0075 | 575.5 ± 189.2 |
| warehouse.map | 50 | `pibt2_mapd_pibt` | 10 | 100% | 100.0% | 476.0 ± 1.8 | 24.61 ± 0.56 | 0.9520 ± 0.0035 | 5.0 ± 0.8 |
| warehouse.map | 50 | `pibt2_mapd_tp` | 10 | 100% | 100.0% | 451.5 ± 8.0 | 47.20 ± 1.15 | 0.9030 ± 0.0160 | 527.0 ± 130.8 |

### 5.1 Lifelong MAPD Statistical Test (Two-sided Mann–Whitney U: `pibt2_mapd_pibt` vs `pibt2_mapd_tp`)

| Map | N | Metric | PIBT-MAPD Med | TP Med | $p$-value | Significant ($p < 0.05$) |
|---|---:|---|---:|---:|---:|:---:|
| warehouse.map | 10 | `throughput` | 0.4590 | 0.4390 | 1.0080e-02 | Yes |
| warehouse.map | 10 | `service_time` | 102.60 | 116.44 | 1.8267e-04 | Yes |
| warehouse.map | 10 | `runtime_ms` | 2.0 | 42.0 | 1.6494e-04 | Yes |
| warehouse.map | 20 | `throughput` | 0.8080 | 0.7530 | 1.8063e-04 | Yes |
| warehouse.map | 20 | `service_time` | 58.74 | 73.04 | 1.8267e-04 | Yes |
| warehouse.map | 20 | `runtime_ms` | 3.0 | 189.0 | 1.7462e-04 | Yes |
| warehouse.map | 30 | `throughput` | 0.9380 | 0.9030 | 2.3697e-04 | Yes |
| warehouse.map | 30 | `service_time` | 32.10 | 46.02 | 1.8267e-04 | Yes |
| warehouse.map | 30 | `runtime_ms` | 3.0 | 302.0 | 1.2855e-04 | Yes |
| warehouse.map | 40 | `throughput` | 0.9530 | 0.9070 | 1.7661e-04 | Yes |
| warehouse.map | 40 | `service_time` | 25.97 | 46.12 | 1.8267e-04 | Yes |
| warehouse.map | 40 | `runtime_ms` | 4.0 | 575.5 | 1.3093e-04 | Yes |
| warehouse.map | 50 | `throughput` | 0.9520 | 0.9030 | 1.6973e-04 | Yes |
| warehouse.map | 50 | `service_time` | 24.61 | 47.20 | 1.8267e-04 | Yes |
| warehouse.map | 50 | `runtime_ms` | 5.0 | 527.0 | 1.2777e-04 | Yes |

## 6. Generated Plots (`benchmarks/results/plots/`)

- `anytime_convergence.png`
- `lifelong_throughput.png`
- `runtime_loglog_empty-48-48.png`
- `runtime_loglog_random-32-32-20.png`
- `runtime_loglog_random-64-64-20.png`
- `suboptimality_empty-48-48.png`
- `suboptimality_random-32-32-20.png`
- `suboptimality_random-64-64-20.png`
- `success_rate_empty-48-48.png`
- `success_rate_random-32-32-20.png`
- `success_rate_random-64-64-20.png`
