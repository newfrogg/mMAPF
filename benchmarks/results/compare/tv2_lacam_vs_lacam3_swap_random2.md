# Comparison report: `tv2_lacam` vs `lacam3_lacam_swap`

- Instances: map `random-32-32-20`, scenario `data/sample/random-32-32-20-random-2.scen`, time limit 10s, seeds [1, 2, 3, 4, 5]
- Mode: OURS adapter vs reference
- Runs per config: 5 (deterministic; trajectory validated independently on both sides)

| N | Ours SR% | Ref SR% | Ours time med±IQR (ms) | Ref time med±IQR (ms) | Ours SoC/LB | Ref SoC/LB | Gap % | p(time) | p(SoC) | Verdict |
|--:|---------:|--------:|-----------------------:|----------------------:|------------:|-----------:|------:|--------:|-------:|:--------|
| 50 | 100.0 | 100.0 | 1.326 ± 3.296 | 16.000 ± 7.000 | 1.130 ± 0.022 | 1.044 ± 0.000 | 8.282 | 0.008 | 0.007 | PASS |
| 100 | 100.0 | 100.0 | 5.337 ± 23.904 | 28.000 ± 9.000 | 1.522 ± 2.340 | 1.162 ± 0.030 | 30.918 | 0.151 | 0.012 | PASS |
