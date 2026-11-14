# Báo cáo Benchmark Thực nghiệm & So sánh 3 Hướng tiếp cận (Đề 10: Large-Scale MAPF)

> **Dữ liệu nguồn (Bộ tinh gọn Đề 10)**: **812 lượt chạy thực tế** (`exp1_scalability`: 228, `exp2_ablation_30seeds`: 484, `exp3_lifelong_mapd`: 100) trên 3 repo gốc (`external/pibt2`, `external/lacam3`, `external/EECBS`), được chuẩn hóa và kiểm tra quỹ đạo độc lập qua [run_all.py](../../run_all.py) (tổng **696/696** nghiệm `solved=1` đều đạt `validated=True` — không va chạm đỉnh, cạnh hay vật cản).  
> **Tài liệu liên kết**: [METRICS.md](../../../METRICS.md) | [BENCHMARK.md](../../../BENCHMARK.md) | [summary.csv](summary.csv) | [report_metrics.md](report_metrics.md)

---

## 1. Phân nhóm 3 Hướng tiếp cận được đánh giá (7 Cấu hình Cốt lõi)

| Hướng tiếp cận | Đại diện (Repo gốc) | Cơ chế cốt lõi | Đánh đổi lý thuyết |
|---|---|---|---|
| **Hướng 1: Rule-based & 1-step Priority Inheritance** | `pibt2_pibt` (`PIBT (no-swap)`, `external/pibt2`) | Quyết định cục bộ từng bước dựa trên kế thừa ưu tiên, không có Swap Trick. | Tốc độ $O(\lvert A\rvert \log \lvert A\rvert)$ mỗi bước; **không đầy đủ (incomplete)** khi gặp hành lang hẹp hoặc mật độ dày (sập SR về `0%–3.3%`). |
| **Hướng 2: Configuration-Space Search & Anytime Rewiring** | `lacam3_lacam_noswap`, `lacam3_lacam_swap`, `lacam3_lacam_star` (`external/lacam3`) | Tìm kiếm DFS lười trong không gian cấu hình (high-level) sinh bước tiếp theo qua PIBT $\pm$ Swap (low-level); `LaCAM*` tinh chỉnh bất kỳ lúc nào qua Dijkstra rewiring. | **Đầy đủ (complete) 100%** tới $N=1.000$ ($\rho = 43.40\%$); bật Swap giảm Makespan rõ rệt; `LaCAM*` tiệm cận chất lượng `EECBS`. |
| **Hướng 3: Coupled Bounded-Suboptimal & Lifelong MAPD** | `eecbs` ($w=1.2$, `external/EECBS`) & `pibt2_mapd_pibt`, `pibt2_mapd_tp` (`external/pibt2/build/mapd`) | **3A (`EECBS`)**: Tìm kiếm 2 tầng đảm bảo cận tối ưu $w = 1.2$. **3B (`MAPD`)**: Giao nhận tác vụ liên tục bằng `PIBT-MAPD` hoặc `Token Passing` (`TP`). | **EECBS** có $\text{SoC}/\text{LB}$ tốt nhất nhưng **vượt ngưỡng `1s`** ngay từ $N \ge 200\text{–}600$. Trong Lifelong MAPD, `PIBT-MAPD` vượt trội `TP` cả về Throughput, Service Time lẫn tốc độ CPU. |

---

## 2. Top 5 Metrics có độ sai khác mạnh nhất giữa 3 Hướng tiếp cận

| Hạng | Metric sai khác mạnh nhất | Biên độ sai khác quan sát (Min vs Max) | Ý nghĩa kỹ thuật rút ra |
|:---:|---|---|---|
| **1** | **Success Rate (%) ở quy mô lớn & mật độ cao** | **`0,0%`** (`pibt2_pibt` ở $N=200$ `random-32-32-20` & $N \ge 600$ `random-64-64-20`; `eecbs` ở $N \ge 200\text{–}600$) vs **`100,0%`** (`lacam3_*`) | Chứng minh thực nghiệm **tính bất toàn** của `PIBT (no-swap)` và **giới hạn tổ hợp** của `EECBS`; tìm kiếm không gian cấu hình của `LaCAM` đưa tỷ lệ thành công lên **100%**. |
| **2** | **Runtime (ms) & Bậc đa thức mở rộng ($\alpha$)** | **1–116 ms** (`PIBT`, `LaCAM`) với $\alpha \approx \mathbf{0.99\text{–}1.28}$ vs **`45.6–460.1 ms`** (`EECBS`, timeout `>1000 ms` ở $N \ge 200\text{–}600$) với **$\alpha = 2.16\text{–}2.96$** | Trên `random-64-64-20`, `EECBS` bùng nổ ở $\alpha = 2.959$ và chạm trần `1s` từ $N=400$, trong khi `LaCAM (with-swap)` vẫn giải **`N=1.000` chỉ trong `114.0 ms`**. |
| **3** | **Suboptimality ($\text{SoC}/\text{LB}$) & Optimality Gap vs `EECBS`** | Tại vùng `EECBS` giải được: `LaCAM*` lệch **`+0,04%` đến `+6,46%`** vs `EECBS`, trong khi `LaCAM` no-star / `PIBT` lệch tới **`+45,95%`**. Tại $N=1.000$ (`empty-48-48`): `LaCAM*` đạt **`1.787`** vs `2.235` (`LaCAM swap`). | Khi không tinh chỉnh anytime, cấu hình DFS đầu tiên tích lũy đường đi dư thừa đáng kể ở mật độ dày; `LaCAM*` kéo $\text{SoC}/\text{LB}$ xuống sát `EECBS` với ý nghĩa thống kê ($p = 3.69 \times 10^{-2}$ ở `Exp 1`, $p \sim 10^{-11}$ ở `Exp 2`). |
| **4** | **Tác động Swap Trick lên Completeness vs Makespan (`Exp 2`)** | `PIBT (no-swap)` sụp còn **`3,3%` SR** ($N=50$); trong `lacam3`, quay lui giữ `100%` SR cho `noswap` nhưng **bật Swap giảm Makespan `80.0 -> 66.5` bước** ($N=200$, $p = 5.52 \times 10^{-6}$) | Tách bạch vai trò từng thành phần: High-level DFS giúp thoát livelock (`3.3% -> 100%`), còn Swap Trick tại mức low-level giảm mạnh thời gian tắc nghẽn nối đuôi (giảm Makespan $p < 0.0064$ ở $N \ge 50$). |
| **5** | **Lifelong MAPD Runtime, Service Time & Throughput (`warehouse.map`)** | Tại $N=40$: Runtime **`4,0 ± 0,8 ms`** (`PIBT-MAPD`) vs **`575,5 ± 189,2 ms`** (`Token Passing`, chậm hơn **~144×**, $p = 1.31 \times 10^{-4}$); Service Time **`25,97`** vs **`46,12 steps/task`**; Throughput **`0,9530`** vs **`0,9070`** | `PIBT-MAPD` lập lịch trực tuyến nhanh hơn hai bậc độ lớn so với Space-Time A* trong `TP`, phục vụ tác vụ nhanh gần gấp đôi và đạt thông lượng tiến sát trần lý thuyết $1.0\text{ task/step}$. |

---

## 3. Kết quả chi tiết từng Thực nghiệm

### 3.1 `Exp 1` — Large-Scale Scalability & `EECBS` Gap ($N = 100 \dots 1{,}000$, `time_limit = 1s`)

Chạy trên 2 bản đồ chuẩn MovingAI: `empty-48-48.map` (mật độ tại $N=1.000$ đạt **43,40%**) và `random-64-64-20.map` (20,2% vật cản). Giá trị là **Median ± IQR**.

| Bản đồ | $N$ | Solver | SR (%) | Init / Total Time (ms) | Suboptimality ($\text{SoC}/\text{LB}$) | Gap vs `EECBS` | Makespan |
|---|---:|---|---:|---:|---:|---:|---:|
| `empty-48-48` | 100 | `pibt2_pibt` | 100% | 2.0 / 2.0 | 1.079 ± 0.006 | +7.90% | 75 |
| `empty-48-48` | 100 | `lacam3_lacam_swap` | 100% | 3.0 / 3.0 | 1.155 ± 0.023 | +15.67% | 75 |
| `empty-48-48` | 100 | `lacam3_lacam_star` | 100% | 20.0 / 1019.0 | **1.013 ± 0.000** | **+0.75%** | 75 |
| `empty-48-48` | 100 | `eecbs` | 100% | 22.9 / 22.9 | **1.005 ± 0.000** | 0.00% | 75 |
| `empty-48-48` | 400 | `pibt2_pibt` | 100% | 13.0 / 13.0 | 1.408 ± 0.013 | +36.08% | 80 |
| `empty-48-48` | 400 | `lacam3_lacam_swap` | 100% | 15.0 / 16.0 | 1.526 ± 0.008 | +45.95% | 80 |
| `empty-48-48` | 400 | `lacam3_lacam_star` | 100% | 132.0 / 1006.0 | **1.055 ± 0.005** | **+1.15%** | 80 |
| `empty-48-48` | 400 | `eecbs` | 100% | 460.1 / 460.1 | **1.043 ± 0.000** | 0.00% | 81 |
| `empty-48-48` | 600 | `eecbs` | **0%** | TO (>1000) | - | - | - |
| `empty-48-48` | 1000 | `pibt2_pibt` | **60%** | 42.0 / 42.0 | 2.067 ± 0.032 | - | 110 |
| `empty-48-48` | 1000 | `lacam3_lacam_noswap` | **100%** | 40.0 / 41.0 | 2.233 ± 0.018 | - | 96 |
| `empty-48-48` | 1000 | `lacam3_lacam_swap` | **100%** | 49.0 / 49.0 | 2.235 ± 0.006 | - | 95 |
| `empty-48-48` | 1000 | `lacam3_lacam_star` | **100%** | 735.0 / 1007.0 | **1.787 ± 0.016** | - | **97** |
| `random-64-64-20` | 200 | `pibt2_pibt` | 100% | 16.0 / 16.0 | 1.270 ± 0.008 | +22.27% | 112 |
| `random-64-64-20` | 200 | `lacam3_lacam_swap` | 100% | 18.0 / 18.0 | 1.346 ± 0.014 | +29.29% | 112 |
| `random-64-64-20` | 200 | `lacam3_lacam_star` | 100% | 65.0 / 1007.0 | **1.043 ± 0.000** | **+0.55%** | 112 |
| `random-64-64-20` | 200 | `eecbs` | 100% | 354.8 / 354.8 | **1.037 ± 0.000** | 0.00% | 113 |
| `random-64-64-20` | 400 | `pibt2_pibt` | **40%** | 47.0 / 47.0 | 1.454 ± 0.015 | - | 112 |
| `random-64-64-20` | 400 | `eecbs` | **0%** | TO (>1000) | - | - | - |
| `random-64-64-20` | 1000 | `pibt2_pibt` | **0%** | - | - | - | - |
| `random-64-64-20` | 1000 | `lacam3_lacam_noswap` | **100%** | 115.0 / 116.0 | 2.556 ± 0.067 | - | 193 |
| `random-64-64-20` | 1000 | `lacam3_lacam_swap` | **100%** | **113.0 / 114.0** | 2.499 ± 0.078 | - | 172 |
| `random-64-64-20` | 1000 | `lacam3_lacam_star` | **100%** | 836.0 / 1009.0 | **1.992 ± 0.014** | - | **134** |

**Hồi quy Log–Log ($T_{\text{init}} \propto N^\alpha$)**:
- `empty-48-48`: `lacam3_lacam_noswap` $\alpha = \mathbf{1.106}$ ($R^2=0.9935$), `lacam3_lacam_swap` $\alpha = \mathbf{1.185}$ ($R^2=0.9973$), `pibt2_pibt` $\alpha = 1.276$, `lacam3_lacam_star` $\alpha = 1.660$, còn `eecbs` là **$\alpha = 2.163$** trước khi timeout ở $N=600$.
- `random-64-64-20`: `lacam3_lacam_noswap` $\alpha = \mathbf{1.210}$, `lacam3_lacam_swap` $\alpha = \mathbf{1.215}$, `lacam3_lacam_star` $\alpha = 1.587$, còn `eecbs` bùng nổ ở **$\alpha = 2.959$** trước khi timeout ở $N=400$.

---

### 3.2 `Exp 2` — Bottleneck Ablation, `30 seeds` & `EECBS` Gap (`random-32-32-20.map`, 484 runs)

| $N$ | `pibt2_pibt` SR / SoC | `lacam_noswap` SoC / Mk | `lacam_swap` SoC / Mk | `lacam_star` SoC / Mk | `eecbs` SR / Time / SoC | Gap `LaCAM*` vs `EECBS` | MWU $p$ (`noswap` vs `swap` Mk) |
|---:|---|---|---|---|---|---|---|
| 20 | 100.0% / 1.193 | 1.211 / 48.0 | 1.211 / 48.0 | **1.020** / 48.0 | 100% / 3.2 ms / 1.025 | **+0.04%** | $1.000$ |
| 50 | **3.3%** / 1.247 | 1.334 / 49.5 | 1.327 / **48.0** | **1.155** / 51.0 | 100% / 68.6 ms / 1.085 | **+6.46%** | **$9.73 \times 10^{-5}$** |
| 100 | **3.3%** / 1.405 | 1.432 / 54.0 | 1.419 / **50.0** | **1.173** / 54.5 | 100% / 122.2 ms / 1.110 | **+5.66%** | **$6.33 \times 10^{-3}$** |
| 200 | **0.0%** / - | 1.890 / 80.0 | 1.848 / **66.5** | **1.477** / **59.5** | **0%** / 1012.8 ms (TO) | - | **$5.52 \times 10^{-6}$** |

> **Nhận xét Ablation (30 seeds):** Thiếu Swap khiến `PIBT` gần như sụp đổ hoàn toàn từ $N \ge 50$ (`3.3% -> 0%`). Khi kết hợp vào `LaCAM`, quay lui DFS đưa tỷ lệ thành công về `100%`, còn **Swap Trick** rút ngắn đáng kể `Makespan` ($p = 5.52 \times 10^{-6}$ ở $N=200$). `LaCAM*` vượt trội cả `LaCAM swap` với $p \sim 10^{-11}\text{–}10^{-12}$ ở mọi $N$ và giữ khoảng cách rất hẹp (`+0.04%–6.46%`) so với `EECBS`.

---

### 3.3 `Exp 3` — Lifelong MAPD (`warehouse.map`, $T = 500$ steps, 10 seeds, 100/100 Validated)

| $N$ | `PIBT-MAPD` Tasks | `TP` Tasks | `PIBT-MAPD` Service Time | `TP` Service Time | `PIBT-MAPD` Throughput | `TP` Throughput | `PIBT-MAPD` Runtime | `TP` Runtime | MWU $p$ (`throughput`) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 229.5 | 219.5 | **102.60 ± 7.78** | 116.44 ± 5.80 | **0.4590 ± 0.0285** | 0.4390 ± 0.0145 | **2.0 ± 1.5 ms** | 42.0 ± 16.5 ms | $1.01 \times 10^{-2}$ |
| 20 | 404.0 | 376.5 | **58.74 ± 2.97** | 73.04 ± 2.41 | **0.8080 ± 0.0250** | 0.7530 ± 0.0285 | **3.0 ± 3.5 ms** | 189.0 ± 89.8 ms | **$1.81 \times 10^{-4}$** |
| 30 | 469.0 | 451.5 | **32.10 ± 1.60** | 46.02 ± 2.85 | **0.9380 ± 0.0055** | 0.9030 ± 0.0210 | **3.0 ± 0.8 ms** | 302.0 ± 228.8 ms | **$2.37 \times 10^{-4}$** |
| 40 | 476.5 | 453.5 | **25.97 ± 1.39** | 46.12 ± 1.38 | **0.9530 ± 0.0090** | 0.9070 ± 0.0075 | **4.0 ± 0.8 ms** | 575.5 ± 189.2 ms | **$1.77 \times 10^{-4}$** |
| 50 | 476.0 | 451.5 | **24.61 ± 0.56** | 47.20 ± 1.15 | **0.9520 ± 0.0035** | 0.9030 ± 0.0160 | **5.0 ± 0.8 ms** | 527.0 ± 130.8 ms | **$1.70 \times 10^{-4}$** |

---

## 4. Kết luận phân chia công việc từ dữ liệu thực nghiệm

1. **TV1 (`PIBT + Swap Trick`)**: Đã thấy rõ `PIBT` không Swap fail từ $N=50$ trên `random-32-32-20` (SR = 3,3%) và $N=400\text{–}600$ trên `random-64-64-20`; cần cài đặt PIBT + Swap Trick, chứng minh Reachability / Incompleteness và phân tích vai trò Swap trên hành lang hẹp.
2. **TV2 (`LaCAM & LaCAM*`)**: Thấy rõ tác dụng của Search không gian cấu hình (`LaCAM` nâng SR lên 100% tới $N=1{,}000$ với $\alpha \approx 1.11\text{–}1.22$) và Anytime rewiring (`LaCAM*` kéo $\text{SoC}/\text{LB}$ từ `2.499 -> 1.992` tại $N=1{,}000$ và giữ Gap $\le 6.46\%$ so với `EECBS`).
3. **TV3 (`Lifelong MAPF` + Đánh giá Thống kê)**: Khai thác giới hạn mở rộng của `EECBS` ($\alpha = 2.16\text{–}2.96$) và `Token Passing`, làm nổi bật ưu thế Throughput (`0.9530` vs `0.9070`), Service Time (`24.61` vs `47.20 steps/task`) và tốc độ online (`21×–144×`) của `PIBT-MAPD` cho bài toán kho vận tiếp diễn.
