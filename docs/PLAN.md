# PLAN.md — Kế hoạch BTL Đề 10 (`tv1`, `tv2`, `tv3`)

> **Tài liệu nền chung:** [README.md](README.md) (bài toán, JSON contract) · [BENCHMARK.md](BENCHMARK.md) (thí nghiệm) · [METRICS.md](METRICS.md) (thước đo) · [Stern et al. 2019](https://arxiv.org/abs/1906.08291) (luật va chạm & format `.map`/`.scen`).

### Phân công thành viên (`tv1`, `tv2`, `tv3`)
| Thành viên | Nhánh | Phạm vi phụ trách chính | Kế hoạch chi tiết |
|---|---|---|---|
| **`tv1`** — Nguyễn Lê Gia Hinh | `feat/tv1` | Tự cài lõi **PIBT + Swap Trick + Backward BFS** (`map_loader`, `dist_table`, `pibt`, `swap_trick`); cung cấp thư viện C++17 dùng chung cho `tv2`, `tv3`; nhánh ablation E2; lý thuyết reachability, tính không complete & độ phức tạp. | [src/tv1/PLAN_TV1.md](src/tv1/PLAN_TV1.md) |
| **`tv2`** — Đinh Vũ Minh Nhật | `feat/tv2` | Tự cài lõi **LaCAM + Zobrist Hashing + Validator + Profiler** (`zobrist_hash`, `hnode`, `lnode`, `lacam`, `validator`, `profiler`); chủ trì chạy E1, E2 (độ nhạy LaCAM\* 1s/10s), E3 (EECBS $w=1.0$) & câu hỏi mở 1–2; lý thuyết completeness, eventual optimality, log–log $\alpha, R^2$ & bảng gap E3. | [src/tv2/PLAN_TV2.md](src/tv2/PLAN_TV2.md) |
| **`tv3`** — Nguyễn Duy Hòa | `feat/tv3` | **(A)** Tự cài lõi **Lifelong MAPD** (`task_generator`, `assignment`, `lifelong_loop`) trên `warehouse.map`/`.pd` + đối chiếu `PIBT-MAPD` vs `Token Passing`; **(B)** Hạ tầng thống kê chung `stats_eval.py` (median ± IQR, Mann–Whitney U) + đo `peak_mem_mb` & phần cứng trong `run_all.py`; chủ trì câu hỏi mở 3, 4, 7; lý thuyết PIBT-MAPD vs TP & well-formed MAPD. | [src/tv3/PLAN_TV3.md](src/tv3/PLAN_TV3.md) |

---

## 0. Quyết định chung & câu hỏi mở

### Đã chốt
| Hạng mục | Quyết định |
|---|---|
| Nhóm & ngôn ngữ | 3 thành viên (`tv1`, `tv2`, `tv3`); tự cài lõi bằng **C++17** (cùng ngôn ngữ với `external/`). |
| Phạm vi ngoài nội dung tìm hiểu riêng | Không tự cài LaCAM\*; lấy anytime/độ nhạy từ `external/lacam3`. Không nghiên cứu LNS/LNS2 độc lập; các nhắc đến refiner trong LaCAM3 được giữ theo ngữ cảnh. |
| Timeout / Seed | **10 s/lượt**; ngẫu nhiên **≥ 30 seed/instance**; EECBS **1 seed** (tất định). |
| Bộ thí nghiệm | **E1** (1.092 lượt), **E2** (360 lượt), **E3** (≈ 366 lượt), **Bonus** (50 lượt + 100 ext) → **≈ 1.818 lượt bắt buộc**. |
| Tách tập & Thống kê | `random-2` = chỉnh tham số; `random-1` = báo cáo. **Median ± IQR**, **Mann–Whitney U** ($\alpha=0{,}05$), **log–log $\alpha, R^2$**. |

### Câu hỏi mở (xem ngữ cảnh trong `PLAN_TV*.md`)
| # | Câu hỏi | Hướng chốt & nơi xử lý |
|---|---|---|
| 1 | E3 giữ $N=40$ trên `room-64-64-8` (EECBS w=1.0 mất `1,28 s`)? | Họp chốt sau E3 pilot ([PLAN_TV2.md](src/tv2/PLAN_TV2.md)) |
| 2 | Thêm LaCAM\* external vào E3 (+~180 lượt)? | Dự kiến: **có**, chốt sau E3 pilot ([PLAN_TV2.md](src/tv2/PLAN_TV2.md)) |
| 3 | Bảng chính E3 có báo thêm makespan hay chỉ SoC? | Dự kiến: chỉ SoC ([PLAN_TV3.md](src/tv3/PLAN_TV3.md)) |
| 4 | Phương án cài đặt phần bonus của `tv3`? | **Đã chốt (2026-11-29):** `tv3` dùng lõi PIBT `tv1` qua `pibt_step_ordered` (A1, `merge.md`, [PLAN_TV3.md](src/tv3/PLAN_TV3.md)) |
| 5 | Mở rộng `empty-8-8` hoặc maze nhỏ không? | Làm nếu còn thời gian |
| 6 | Timeline chi tiết theo tuần (6–8 tuần) | Họp nhóm đầu tiên (khung tại mục 4) |
| 7 | Số lượt chạy & tổng thời gian thật | Cập nhật sau mỗi đợt chạy ([PLAN_TV3.md](src/tv3/PLAN_TV3.md)) |

---

## 1. Quy tắc nguồn kiến thức (Bắt buộc — mục 5.3)

⛔ **Cấm đọc/copy mã nguồn thuật toán** trong `external/pibt2/pibt2/src`, `external/lacam3/lacam3/src`, `external/EECBS/src` khi cài lõi `src/tv*/`.

| Nguồn | Cho phép? | Mục đích |
|---|---|---|
| **Paper gốc** (pseudocode, chứng minh), tài liệu nhóm, `benchmarks/*.py` | ✅ Bắt buộc | Thiết kế, hiện thực lõi và pipeline đánh giá |
| README, build flags & binary đã build trong `external/*` | ✅ Chỉ chạy | Build và chạy đối chiếu với solver tự cài |
| **Mã nguồn `external/*/src/`** | ⛔ Cấm | Ngoại lệ duy nhất: đối chiếu định dạng output/metric (không dùng cho logic thuật toán) |

---

## 2. Yêu cầu bắt buộc của đề & Checklist báo cáo

1. ☐ **Tự cài lõi + Unit test** (mục 5.3): solver trong `src/tv1/`, `src/tv2/`, bonus `src/tv3/`.
2. ☐ **6 điểm bắt buộc (mục 3.2)**: định nghĩa hình thức; tính đúng & completeness/reachability; độ phức tạp; log–log + profiling 1 instance + số node mọi lượt; ablation + độ nhạy tham số; optimality gap trên instance nhỏ.
3. ☐ **Quy chuẩn thực nghiệm (mục 3.3)**: seed cố định; tách `random-2`/`random-1`; ≥ 30 lần/instance; `SR` (%) + `validated` (5 luật); `Runtime` (median ± IQR, tách init); `SoC`, `Makespan`, `SoC/LB`; `Mann–Whitney U` ($\alpha=0{,}05$); ghi phần cứng + **bộ nhớ đỉnh (MB)**.
4. ☐ **E1–E3 & Anytime**: ≥ 2 bản đồ, 100–1.000 robot vs EECBS w=1.2 (E1/E2) và w=1.0 (E3); đường anytime (LaCAM\* external).
5. ☐ **Bonus & Lý thuyết**: throughput & service time (Lifelong MAPD); chứng minh lý thuyết theo phân công `tv1`/`tv2`.
6. ☐ **Hồ sơ nộp (mục 6)**: Báo cáo PDF + Video 20–25 phút + Git repo (mỗi thành viên commit bằng tài khoản riêng).

---

## 3. Phân công thí nghiệm & dữ liệu sẵn sàng

### 3.1. Vai trò trên 3 thí nghiệm + bonus ([BENCHMARK.md](BENCHMARK.md))
| Thí nghiệm | Bản đồ | $N$ | Lượt | `tv1` | `tv2` | `tv3` |
|---|---|---|---:|---|---|---|
| **E1** Quy mô lớn | `empty-48-48`, `random-64-64-20` | 100–1.000 | 1.092 | Cung cấp solver | Chủ trì chạy + LaCAM\* / EECBS | Thống kê + vẽ |
| **E2** Ablation + độ nhạy | `random-32-32-20` | 50/100/200 | 360 | Nhánh ablation (swap) | Độ nhạy LaCAM\* (1 s vs 10 s) | Thống kê + vẽ |
| **E3** Optimality gap | `random-32-32-10`, `room-64-64-8` | 10/20/40 | ≈ 366 | Cung cấp solver | Chủ trì chạy + EECBS w=1.0 | Bảng gap |
| **Bonus** Lifelong | `warehouse.map` + `.pd` | 10–50 | 50 + 100 ext | Hỗ trợ core theo `PLAN_TV1.md` | — | Chủ trì toàn bộ |

### 3.2. Dữ liệu `data/sample/` (đã kiểm tra không trùng, hợp lệ)
| Bản đồ | Ô trống | Scen `r1 / r2` | Thí nghiệm | Ghi chú |
|---|---:|---|---|---|
| `empty-48-48` | 2.304 | 1.000 / 1.000 | E1 | $N=1.000 \implies \rho = 43{,}4\%$ |
| `random-64-64-20` | 3.270 | 1.000 / 1.000 | E1 | Nhiều nút thắt cục bộ |
| `random-32-32-20` | 819 | 409 / 409 | E2 | Nhiều ngõ cụt |
| `random-32-32-10` | 922 | 461 / 461 | E3 | EECBS w=1.0 ($N=40$): ~6 ms |
| `room-64-64-8` | 3.232 | 1.000 / 1.000 | E3 | EECBS w=1.0 ($N=40$): `1,28 s` (câu hỏi 1) |
| `warehouse.map`/`.pd` | 635 (302 `s`, 50 `e`) | dùng `.pd` | Bonus | Well-formed khi $N \le 50$ |

---

## 4. Pipeline tích hợp, lộ trình & lưu ý kỹ thuật

- **Giao tiếp solver (`tv1`, `tv2`, `tv3`):** Tuân thủ JSON Contract tại [README.md §5](README.md#5-script-đối-chiếu-bản-gốc-benchmarkscompare_with_referencepy) (template `benchmarks/ours_stub_solver.py`). Chạy benchmark: `python3 benchmarks/run_all.py --exp all && python3 benchmarks/analyze_and_plot.py`.
- **Lộ trình khung (6–8 tuần):** **P0 (W1)** chuẩn hóa Git + chốt interface `tv1`–`tv2`–`tv3` & câu hỏi 4 → **P1 (W2–3)** hoàn thiện lõi + unit test + pilot đối chiếu → **P2 (W4–5)** chạy E1, E2 + E3 pilot (chốt câu hỏi 1–2) + lý thuyết → **P3 (W6–7)** E3, bonus, thống kê & biểu đồ → **P4 (W8)** hoàn tất PDF, video 20–25 phút, repo.
- **Lưu ý kỹ thuật cốt lõi:**
  - Không so chéo **SoL** (đường anytime `lacam3`) với **SoC** (kết quả cuối).
  - Không so `runtime_ms` tổng của LaCAM\* (~10 s) với thuật toán khác — dùng `initial_runtime_ms`.
  - Code tự cài dùng `steady_clock` số thực ms (tránh làm tròn `0 ms` như external).
  - Lượt timeout (10 s) tính fail vào `SR`, **loại khỏi** `median runtime`; chạy tuần tự, build `-j2` (RAM 8 GB).
  - Dữ liệu cũ 812 lượt (1 s) nằm ở `benchmarks/results/archive_probe_1s/` chỉ mang tính thăm dò.

### Việc triển khai P0
- ☑ Cấu hình repo (`.gitignore`, `.gitmodules`, `config.yaml`, hỗ trợ `json_command` & `peak_mem_mb` trong `run_all.py` / `analyze_and_plot.py`).
- ☐ Mỗi thành viên cấu hình `git user.name`/`user.email` riêng; chốt interface `tv1`–`tv2`–`tv3`, câu hỏi 4 và timeline chi tiết (câu hỏi 6), triển khai P0 theo từng file `src/tv*/PLAN_TV*.md`.