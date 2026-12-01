# Comparison report: `tv2_lacam` vs `lacam3_lacam_swap`

- Instances: map `random-32-32-20`, scenario `data/sample/random-32-32-20-random-1.scen`, time limit 10s, seeds [1, 2, 3]
- Mode: OURS adapter vs reference
- Runs per config: 3 (deterministic; trajectory validated independently on both sides)

| N | Ours SR% | Ref SR% | Ours time med±IQR (ms) | Ref time med±IQR (ms) | Ours SoC/LB | Ref SoC/LB | Gap % | p(time) | p(SoC) | Verdict |
|--:|---------:|--------:|-----------------------:|----------------------:|------------:|-----------:|------:|--------:|-------:|:--------|
| 50 | 100.0 | 100.0 | 0.837 ± 0.281 | 12.000 ± 4.000 | 1.300 ± 0.012 | 1.158 ± 0.002 | 12.290 | 0.100 | 0.077 | PASS |
| 100 | 100.0 | 100.0 | 1.917 ± 0.637 | 28.000 ± 19.000 | 1.367 ± 0.100 | 1.171 ± 0.012 | 16.711 | 0.100 | 0.077 | PASS |
