# Comparison report: `tv1_pibt_swap_off` vs `pibt2_pibt`

- Instances: map `random-32-32-20`, scenario `data/sample/random-32-32-20-random-2.scen`, time limit 10s, seeds [1, 2, 3, 4, 5]
- Mode: OURS adapter vs reference
- Runs per config: 5 (deterministic; trajectory validated independently on both sides)

| N | Ours SR% | Ref SR% | Ours time med±IQR (ms) | Ref time med±IQR (ms) | Ours SoC/LB | Ref SoC/LB | Gap % | p(time) | p(SoC) | Verdict |
|--:|---------:|--------:|-----------------------:|----------------------:|------------:|-----------:|------:|--------:|-------:|:--------|
| 50 | 100.0 | 100.0 | 0.430 ± 0.688 | 1.000 ± 0.000 | 1.131 ± 0.018 | 1.114 ± 0.040 | 1.552 | 0.119 | 0.310 | PASS |
| 100 | 0.0 | 0.0 | n/a ± n/a | n/a ± n/a | n/a ± n/a | n/a ± n/a | n/a | n/a | n/a | WARN |
