# Comparison report: `ours_stub_astar` vs `pibt2_pibt`

- Instances: map `random-32-32-10`, scenario `data/sample/random-32-32-10-random-1.scen`, time limit 1s, seeds [1, 2]
- Mode: OURS adapter vs reference
- Runs per config: 2 (deterministic; trajectory validated independently on both sides)

| N | Ours SR% | Ref SR% | Ours time med±IQR (ms) | Ref time med±IQR (ms) | Ours SoC/LB | Ref SoC/LB | Gap % | p(time) | p(SoC) | Verdict |
|--:|---------:|--------:|-----------------------:|----------------------:|------------:|-----------:|------:|--------:|-------:|:--------|
| 10 | 100.0 | 100.0 | 14.037 ± 5.563 | 0.000 ± 0.000 | 1.000 ± 0.000 | 1.002 ± 0.006 | -0.215 | 0.221 | 0.617 | PASS |
