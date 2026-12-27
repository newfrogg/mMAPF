# PLAN_TV3.md — Kế hoạch `tv3`: Lifelong MAPD (Bonus) + Hạ tầng Thống kê (`src/tv3/`)

> **Phụ trách: `tv3` — Nguyễn Duy Hòa** (nhánh `feat/tv3`). Tài liệu chung & quy tắc nguồn kiến thức: [PLAN.md](../../PLAN.md).
> **2 mảng song song:** **(A)** Tự cài lõi Lifelong MAPD (bonus); **(B)** Hạ tầng thống kê & đo đạc dùng chung cho `tv1`, `tv2`, `tv3` (median/IQR, Mann–Whitney, Peak RSS, phần cứng). **Đã chốt (A1, 2026-11-29):** dùng chung lõi PIBT của `tv1` (`make_map_from_grid`, `DistTableCache`, `pibt_step_ordered`).

---

## 1. Mục tiêu

- Tự cài **Lifelong MAPD** trên `warehouse.map`/`.pd` ($T=500$ bước), đo **Throughput** và **Service time** (bonus +1).
- Chuẩn hóa **`stats_eval.py`** (từ `analyze_and_plot.py`) dùng chung cho cả nhóm.
- Bổ sung đo **Peak RSS (`peak_mem_mb`)** và bảng **phần cứng** vào `run_all.py` (mục 3.3).
- Đối chiếu với 100 lượt `external/pibt2` (`PIBT-MAPD` vs `Token Passing`); chủ trì câu hỏi mở 3, 4, 7.

---

## 2. Tài liệu tham khảo

- **Paper (chính — quy tắc [PLAN.md §1](../../PLAN.md#1-quy-tắc-nguồn-kiến-thức-bắt-buộc--mục-53)):**
  - Ma et al. (AAMAS 2017): Token Passing, điều kiện *well-formed MAPD* ($N \le 50$ trên warehouse) và deadlock của TP.
  - Okumura et al. (AIJ 2022, [arXiv:1901.11282](https://arxiv.org/abs/1901.11282)): phần MAPD (gán tác vụ 1 bước).
  - Stern et al. (SoCS 2019, [arXiv:1906.08291](https://arxiv.org/abs/1906.08291)): ngữ nghĩa `.pd` (`s`/`e`); LLLG 2026 ([arXiv:2605.16855](https://arxiv.org/abs/2605.16855)) đọc lướt.
- **Repo:** [METRICS.md](../../METRICS.md) (§2.6 lifelong, §5 thống kê), [analyze_and_plot.py](../../benchmarks/analyze_and_plot.py), [run_all.py](../../benchmarks/run_all.py), [config.yaml](../../benchmarks/config.yaml) (`exp4_lifelong_mapd`), [BENCHMARK.md](../../BENCHMARK.md) (bonus & phụ lục A), `data/sample/warehouse.map`/`.pd`, [PLAN_TV1.md §4](../tv1/PLAN_TV1.md#4-interface-cung-cấp-cho-tv2-tv3-deadline-cuối-p0).
- ⛔ **Cấm đọc khi cài lõi:** `external/pibt2/pibt2/src/` (chỉ chạy binary `external/pibt2/build/mapd` để đối chiếu).

---

## 3. Công việc chi tiết

### Mảng A — Lifelong MAPD (tự cài)
| # | Module / Việc | Giai đoạn | Nội dung & Tiêu chí xong (DoD) |
|---|---|---|---|
| 1 | `task_generator.h/.cpp` | P1 | Sinh đơn `s → s` theo `task_frequency=1.0`, `task_num=500`, cố định seed. *Đạt:* unit test đúng tần suất & tái lập. |
| 2 | `assignment.h/.cpp` | P1 | Gán đơn cho robot rảnh theo luật 1 bước (câu hỏi 4). *Đạt:* không gán trùng 2 robot cùng 1 đơn. |
| 3 | `lifelong_loop.h/.cpp` | P1–P2 | Mô phỏng 500 bước (dùng core PIBT `tv1`), đo `throughput`, `service_time`. *Đạt:* 50 lượt ($N=10..50$, 10 seed) không deadlock. |
| 4 | Đối chiếu external | P2–P3 | So own vs 100 lượt `PIBT-MAPD` / `TP` từ `external/pibt2` kèm Mann–Whitney $p$. |

### Mảng B — Hạ tầng thống kê & đo đạc chung
| # | Module / Việc | Giai đoạn | Nội dung & Tiêu chí xong (DoD) |
|---|---|---|---|
| 5 | `stats_eval.py` | P0–P1 | Mở rộng `analyze_and_plot.py`: median ± IQR, Mann–Whitney U ($\alpha=0{,}05$), biểu đồ dùng chung cho 3 thành viên. |
| 6 | Peak RSS + Phần cứng | P0–P1 | Tích hợp đo `peak_mem_mb` (`/usr/bin/time -v` hoặc `getrusage`) vào `run_all.py` + ghi cấu hình CPU/RAM/OS. |
| 7 | Tổng hợp số liệu | P2–P3 | Cập nhật số lượt thật (câu hỏi 7), bảng E3 gap (câu hỏi 3), đồng bộ kết quả vào README/BENCHMARK. |

---

## 4. Phối hợp với `tv1`, `tv2`

- **Nhận từ `tv1` (A1, đã tích hợp):** `make_map_from_grid` (`map_loader.h`), `DistTableCache` (`dist_table.h`, lazy per-goal backward BFS), `pibt_step_ordered` (`pibt.h`, mechanism PIBT nhận thứ tự ưu tiên từ policy Algorithm 3 của `tv3`).
- **Giao cho cả nhóm:** `stats_eval.py`, trường `peak_mem_mb` trong JSON kết quả, và bảng thông số phần cứng.

---

## 5. Unit test (Bắt buộc — mục 5.3)

- `TaskGenerator`: đúng `task_frequency` và tái lập chuỗi tác vụ theo `seed`.
- `Assignment`: không gán 2 robot vào cùng 1 tác vụ tại mọi thời điểm.
- `Metrics`: `throughput` và `service_time` tính lại từ log quỹ đạo khớp với số solver tự báo.
- `Collision-free`: mọi bước trong 500 timestep thỏa mãn không trùng ô / không xuyên cạnh (`run_all` với `goals=None`).

---

## 6. Đối chiếu với bản gốc

```bash
python3 benchmarks/run_all.py --exp exp4_lifelong_mapd
python3 benchmarks/analyze_and_plot.py   # sinh biểu đồ lifelong_throughput.png
```

---

## 7. Nội dung báo cáo phụ trách

- **So sánh PIBT-MAPD vs Token Passing:** lý giải vì sao PIBT-MAPD nhanh hơn nhiều (luật 1 bước vs A\* không-thời gian) và hiện tượng deadlock của TP khi tải cao trên bản đồ *well-formed* ($N \le 50$).
- **Quy chuẩn thống kê & Phần cứng:** giải thích median ± IQR, Mann–Whitney $U$, loại bỏ timeout khỏi median runtime; lập bảng Peak RSS (MB) và thông số phần cứng cho toàn bộ solver.
- **Bảng E3 Optimality Gap:** phối hợp `tv1`, `tv2` tổng hợp sau khi chốt câu hỏi 3.

---

## 8. Mốc thực hiện, Câu hỏi mở & DoD

- **Câu hỏi mở chủ trì:** Câu 3 (E3 thêm makespan hay chỉ SoC?), Câu 4 (chốt PIBT-MAPD step-by-step cùng `tv1` ở tuần 1), Câu 7 (cập nhật tổng lượt & thời gian chạy thật).
- **Lộ trình:** **P0** chốt câu hỏi 4, khởi tạo mảng B → **P1** hoàn tất mảng B, cài mảng A + unit test → **P2** pilot lifelong, xử lý số liệu E1/E2 cho nhóm → **P3** chạy 50 lượt own, đối chiếu external, chốt bảng E3/README → **P4** hoàn tất PDF & video.
- **DoD:** ☐ 50 lượt lifelong chạy đủ 500 bước không deadlock (`validated=True`) · ☐ 4 unit test pass · ☐ `stats_eval.py` và `peak_mem_mb` vận hành ổn cho cả nhóm · ☐ Có bảng đối chiếu kèm p-value và phần báo cáo (§7).
## 9. Implementation decisions (2026-11-14)

Implementation order: (1) core modules and injectable movement API; (2) shared
statistics and run-time hardware metadata; (3) independent event/metric validation
and tests; (4) 50 own + 100 external warehouse evaluations and report.

Question 4: use paper Algorithm 3 step-by-step task assignment. Đã đổi sang core
`tv1` qua `pibt_step_ordered` + `DistTableCache` + `make_map_from_grid` (A1,
2026-11-29; xem `merge.md`), xoá recursion PIBT cục bộ.
Question 3: retain SoC in the main E3 gap table, with makespan supplementary.
Question 7: actual counts/timing are recorded separately in
`benchmarks/results/tv3/summary.csv` and `report_metrics.md`.
See [README.md](README.md) for commands, contracts, theory and limitations.

Verified outcome: 50/50 own + 100/100 external runs completed all 500 steps and
validated. Four C++ test areas pass (generation, assignment, metrics, collisions),
with Python tests covering resource measurement, shared statistics, and rejection
of tampered task logs. The throughput plot and all pairwise p-value tables are
produced. Full E1–E3 synthesis and the group's PDF/video remain later project
milestones; no new E3 measurements are claimed here.
