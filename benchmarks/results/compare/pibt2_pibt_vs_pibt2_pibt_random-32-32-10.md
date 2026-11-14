# Comparison report: `pibt2_pibt` vs `pibt2_pibt`

- Instances: map `random-32-32-10`, scenario `data/sample/random-32-32-10-random-1.scen`, time limit 1s, seeds [1, 2, 3]
- Mode: SELF-CHECK (ours == reference binary)
- Runs per config: 3 (deterministic; trajectory validated independently on both sides)

| N | Ours SR% | Ref SR% | Ours time med±IQR (ms) | Ref time med±IQR (ms) | Ours SoC/LB | Ref SoC/LB | Gap % | p(time) | p(SoC) | Verdict |
|--:|---------:|--------:|-----------------------:|----------------------:|------------:|-----------:|------:|--------:|-------:|:--------|
| 10 | 100.0 | 100.0 | 0.000 ± 0.000 | 0.000 ± 0.000 | 1.004 ± 0.004 | 1.004 ± 0.004 | 0.000 | 1.000 | 1.000 | PASS |
