# Comparison report: `tv1_pibt_swap_off` vs `pibt2_pibt`

- Instances: map `random-32-32-10`, scenario `data/sample/random-32-32-10-random-1.scen`, time limit 10s, seeds [1, 2, 3]
- Mode: OURS adapter vs reference
- Runs per config: 3 (deterministic; trajectory validated independently on both sides)

| N | Ours SR% | Ref SR% | Ours time med±IQR (ms) | Ref time med±IQR (ms) | Ours SoC/LB | Ref SoC/LB | Gap % | p(time) | p(SoC) | Verdict |
|--:|---------:|--------:|-----------------------:|----------------------:|------------:|-----------:|------:|--------:|-------:|:--------|
| 10 | 100.0 | 100.0 | 0.083 ± 0.032 | 0.000 ± 0.000 | 1.000 ± 0.013 | 1.004 ± 0.004 | -0.429 | 0.064 | 1.000 | PASS |
| 20 | 100.0 | 100.0 | 0.157 ± 0.024 | 0.000 ± 0.000 | 1.015 ± 0.047 | 1.013 ± 0.051 | 0.209 | 0.064 | 1.000 | PASS |
