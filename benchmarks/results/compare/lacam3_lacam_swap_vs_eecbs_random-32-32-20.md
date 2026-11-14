# Comparison report: `lacam3_lacam_swap` vs `eecbs`

- Instances: map `random-32-32-20`, scenario `data/sample/random-32-32-20-random-1.scen`, time limit 2s, seeds [1, 2, 3]
- Mode: CROSS-REFERENCE A/B (both sides are config.yaml solvers)
- Runs per config: 3 (deterministic; trajectory validated independently on both sides)

| N | Ours SR% | Ref SR% | Ours time med±IQR (ms) | Ref time med±IQR (ms) | Ours SoC/LB | Ref SoC/LB | Gap % | p(time) | p(SoC) | Verdict |
|--:|---------:|--------:|-----------------------:|----------------------:|------------:|-----------:|------:|--------:|-------:|:--------|
| 20 | 100.0 | 100.0 | 0.000 ± 0.000 | 3.178 ± 2.170 | 1.220 ± 0.084 | 1.025 ± 0.000 | 19.036 | 0.064 | 0.064 | PASS |
| 30 | 100.0 | 100.0 | 0.000 ± 0.000 | 5.031 ± 0.832 | 1.268 ± 0.127 | 1.027 ± 0.000 | 23.474 | 0.064 | 0.064 | PASS |
