# BENCHMARK.md — Kế hoạch Thí nghiệm (Đề 10)

> Bộ thí nghiệm gồm **3 thí nghiệm bắt buộc (E1–E3) + 1 phần bonus Lifelong MAPD**, tổng **≈ 1.818 lượt bắt buộc** (chạy mỗi lượt = thuật toán × bản đồ × $N$ × seed). Định nghĩa công thức xem tại [METRICS.md](METRICS.md).

---

## 1. Phạm vi & quy chuẩn thực nghiệm (Mục 3.3)

| Tham số | Quy chuẩn đã chốt |
|---|---|
| Solver tự cài / Không cài | Tự cài lõi **C++17** (`tv1`, `tv2`, bonus `tv3`); **không cài** LaCAM\* (`external/lacam3`) và LNS. |
| Đối chiếu `external/` | `external/pibt2`, `external/lacam3`, `external/EECBS`. |
| Timeout & Seed | **10 s/lượt** (quá giờ = fail, không tính vào median runtime); seed cố định, ngẫu nhiên **≥ 30 seed/instance**. |
| Tập chỉnh vs báo cáo | Chỉnh tham số trên `*-random-2.scen`; chỉ báo cáo số liệu trên `*-random-1.scen`. |
| Thống kê & Phần cứng | **Median ± IQR**; **Mann–Whitney U** hai phía ($\alpha = 0{,}05$); ghi CPU, RAM (8 GB, `max_workers: 1`), **Peak RSS (MB)**. |

---

## 2. Bản đồ benchmark (`data/sample/`)

| Bản đồ | Kích thước | Ô trống / Cản | Dùng cho | Scen (`r1 / r2`) | Đặc điểm chính |
|---|---:|---:|---|---|---|
| `empty-48-48` | 48 × 48 | 2.304 (0%) | E1 | 1.000 / 1.000 | Mở; $N=1.000 \implies \rho = 43{,}4\%$ |
| `random-64-64-20` | 64 × 64 | 3.270 (20%) | E1 | 1.000 / 1.000 | Nút thắt cục bộ ở quy mô lớn |
| `random-32-32-20` | 32 × 32 | 819 (20%) | E2 | 409 / 409 | Ngõ cụt dày, dễ kẹt PIBT không swap |
| `random-32-32-10` | 32 × 32 | 922 (10%) | E3 | 461 / 461 | Lưới thưa ($N=40 \implies 4{,}3\%$) |
| `room-64-64-8` | 64 × 64 | 3.232 (21%) | E3 | 1.000 / 1.000 | Phòng nối hành lang cửa 1 ô |
| `warehouse.map` | 35 × 21 | 635 (14%) | Bonus | `.pd` | 302 `s` (lấy/trả), 50 `e` (đỗ) |

* Toàn bộ scen đã kiểm tra đủ dòng, không trùng start/goal và nằm trên ô trống. `empty-8-8.map` chỉ dùng cho unit test (chưa có scen).

---

## 3. Chi tiết thí nghiệm

### E1 — Mở rộng quy mô (Mục 4.3)
- **Bản đồ:** `empty-48-48`, `random-64-64-20` · **$N \in \{100, 200, 400, 600, 800, 1.000\}$**.
- **Số lượt (`1.092`):** PIBT tự cài (30 seed = 360) + LaCAM tự cài (30 seed = 360) + LaCAM\* external 10 s (30 seed = 360) + EECBS $w=1.2$ (1 seed = 12).
- **Metric:** SR, runtime, SoC/LB, log–log $\alpha$, optimality gap vs EECBS, đường anytime của LaCAM\*.

### E2 — Ablation & độ nhạy tham số (Mục 3.2)
- **Bản đồ:** `random-32-32-20` · **$N \in \{50, 100, 200\}$** · **30 seed**.
- **Ablation PIBT (`180` lượt):** bật vs tắt Swap Trick (2 × 3 × 30) → đo tác động lên SR, SoC và p-value.
- **Độ nhạy ngân sách LaCAM\* (`180` lượt):** 1 s vs 10 s (2 × 3 × 30) → đo thay đổi chất lượng anytime.
- **Tổng E2:** **360 lượt**.

### E3 — Optimality gap trên instance nhỏ (Mục 3.2)
- **Bản đồ:** `random-32-32-10`, `room-64-64-8` · **$N \in \{10, 20, 40\}$** · So chuẩn **EECBS $w=1.0$** (`Gap = (SoC_own − SoC_EECBS_w1) / SoC_EECBS_w1 × 100%`).
- **Pilot EECBS $w=1.0$ đã chạy:** `random-32-32-10` ($232 / 474 / 940$, ~1–6 ms); `room-64-64-8` ($472$ ~2 ms, $1.055$ ~18 ms, $2.278$ **`1,28 s`** tại $N=40$).
- **Số lượt dự kiến:** **≈ 366 lượt** (PIBT own + LaCAM own × 30 seed + EECBS w=1.0; +~180 nếu thêm LaCAM\* external).
- **Câu hỏi mở:** (1) Giữ $N=40$ trên `room-64-64-8` hay giới hạn $N \le 20$? (2) Thêm LaCAM\* external 10 s vào E3? (3) Mở rộng `empty-8-8`? (4) Báo thêm makespan gap không? (5) So khớp xu hướng own vs external trên cùng bộ E3.

### Bonus — Lifelong MAPD (+1 điểm)
- **Bản đồ:** `warehouse.map`/`.pd`, $T = 500$ bước, `task_frequency = 1.0`, **$N \in \{10, 20, 30, 40, 50\}$**, **10 seed** (`tv3` tự cài: **50 lượt** + đối chiếu **100 lượt** `external/pibt2`: `PIBT-MAPD` vs `Token Passing`).
- **Metric:** Throughput (đơn/bước) và Service time (bước chờ/đơn).

---

## 4. Tổng hợp số lượt & Danh mục solver

| Phần | E1 | E2 | E3 | **Tổng bắt buộc** | Bonus (tự cài + ext) |
|---|---:|---:|---:|---:|---:|
| Số lượt | 1.092 | 360 | ≈ 366 (+~180) | **≈ 1.818** | 50 (+ 100) |

*Thời gian chạy ước lượng **1,5–2 giờ** (chủ yếu do LaCAM\* dùng trọn ngân sách 10 s).*

| ID trong `config.yaml` | Vai trò / Nguồn | Thí nghiệm |
|---|---|---|
| `tv1_pibt`, `tv2_lacam`, `tv3_lifelong` | Solver tự cài (`src/tv1..3/`) | E1–E3 / Bonus |
| `pibt2_pibt`, `lacam3_lacam_swap` | Bản gốc (`external/pibt2`, `external/lacam3`) | Đối chiếu |
| `lacam3_lacam_star_t10`, `_t1` | LaCAM\* anytime (`--checkpoints-duration 0.2`) | E1, E2, E3 |
| `eecbs`, `eecbs_w10` | `external/EECBS` (`--suboptimality=1.2` / `1.0`) | E1–E2 / E3 |
| `pibt2_mapd_pibt`, `pibt2_mapd_tp` | `external/pibt2/build/mapd` (`PIBT-MAPD`, `TP`) | Bonus |

---

## 5. Kết quả & Phụ lục thăm dò (1 s)

> **Trạng thái:** Chưa chạy theo cấu hình chính thức 10 s / 30 seed. Bảng chính thức sẽ lưu tại `benchmarks/results/`.

**Phụ lục A — Dữ liệu thăm dò cũ (812 lượt, timeout 1 s, `archive_probe_1s/`):**
- **PIBT thuần:** `random-32-32-20` đạt SR 100% ($N=20$) → **3,3%** ($N=50, 100$) → **0%** ($N=200$); `empty-48-48` ($N=1.000$) đạt **60%**; `random-64-64-20` đạt 40% ($N=400$) → **0%** ($N \ge 600$).
- **EECBS ($w=1.2$):** Hết 1 s từ $N \ge 600$ (`empty-48-48`) và $N \ge 400$ (`random-64-64-20`).
- **LaCAM / LaCAM\* (external):** SR **100%** tới $N=1.000$; trên `empty-48-48` $N=1.000$, LaCAM\* giảm SoC/LB từ **2,235** xuống **1,787** ($p = 0{,}037$).
- **Lifelong MAPD (`warehouse`, $N=40$):** PIBT-MAPD vs Token Passing: **4 ms** vs **575 ms** ($p = 1{,}3 \times 10^{-4}$).

---

## 6. Lệnh tái lập

```bash
python3 benchmarks/run_all.py --exp all       # chạy theo benchmarks/config.yaml
python3 benchmarks/analyze_and_plot.py        # sinh summary.csv, report_metrics.md, plots/
python3 benchmarks/compare_with_reference.py --ref <solver-gốc> --ours-cmd "<lệnh> {instance}" ...
```