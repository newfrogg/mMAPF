# Tổng hợp kết quả Pha 1 & Pha 2 (`benchmarks/results/compare/`)

Tài liệu tóm tắt kết quả chạy kiểm chứng unit tests (Pha 1), đối chiếu bản gốc trên tập chỉnh tham số `random-2` (§3.3 & §5.3), profiling 1 instance của `tv2` (§3.2.4) và demo `tv3` (Pha 2).

| File | Hạng mục | Kết quả tóm tắt |
|---|---|---|
| `phase1_tests.log` | Pha 1 — Build Release & Unit tests 3 TV | `tv1` ctest 2/2 PASS, `tv2_tests` 4/4 PASS, `tv3_tests` PASS, `test_tv3.py` 3/3 OK. |
| `tuning_random2_tv1_swap_off_vs_pibt2.md` | Pha 2 (TV1) — `tv1_pibt_swap_off` vs `pibt2_pibt` trên `random-32-32-20-random-2.scen` | `N=50`: 100% vs 100% SR (0.43 ms vs 1.00 ms, gap 1.55%); `N=100`: cả hai 0% SR (deadlock/bất khả hoàn chỉnh khi không có LaCAM). |
| `tuning_random2_tv1_swap_on_vs_pibt2.md` | Pha 2 (TV1) — `tv1_pibt` (`--swap on`) vs `pibt2_pibt` trên `random-32-32-20-random-2.scen` | `N=50`: 100% vs 100% SR (0.33 ms vs 1.00 ms, gap 1.55%); `N=100`: cả hai 0% SR trên bản đồ 32x32 20% vật cản của tập `random-2`. |
| `tv2_lacam_vs_lacam3_swap_random2.md` | Pha 2 (TV2) — `tv2_lacam` vs `lacam3_lacam_swap` trên `random-32-32-20-random-2.scen` | `N=50`: 100% SR (1.33 ms vs 16.00 ms); `N=100`: 100% SR (5.34 ms vs 28.00 ms), giải hoàn toàn tập instance mà PIBT đơn thuần bế tắc. |
| `tv2_profile_random-64-64-20_N400.json` & `.profile.txt` | Pha 2 (TV2) — Profiling `lacam --profile` trên `random-64-64-20` (`N=400`, seed 1) | `solved=True`, `SoC=25735`, `HNodes=123`, `LNodes=675`, `iterations=130`; tổng 175.33 ms gồm BFS/Init 48.7%, Hash/Set 28.4%, PIBT 20.2%, Alloc/Other 2.7%. |
| `tv3_demo_warehouse_N30.log` | Pha 2 (TV3) — Demo `warehouse.map` (`N=30`, 500 tasks, 500 bước) + `validate_task_log` | `solved=1`, `validated=True`, `tasks_finished=467`, `throughput=0.934`, `service_time=31.6424`, `runtime=57.08 ms`, `peak_mem=8.09 MB`. |
