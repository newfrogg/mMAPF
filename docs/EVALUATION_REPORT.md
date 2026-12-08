# Đánh Giá, Phân Tích & Nhận Định Thực Nghiệm — Chủ Đề 10 (MAPF Quy Mô Lớn)

> **Tài liệu tổng hợp sau chạy lại toàn bộ 1.968 lượt thực nghiệm** đối chiếu trực tiếp từng điều khoản yêu cầu trong đề bài BTL chính thức (`Advanced_Algorithms_De_tai_BTL_VI.pdf`, NotebookLM `Adv_Algo`) với dữ liệu tại [summary.csv](../benchmarks/results/summary.csv), [report_metrics.md](../benchmarks/results/report_metrics.md), `benchmarks/results/plots/` (20 biểu đồ PNG) và `benchmarks/results/compare/`.

---

## 1. Kiểm toán Thực nghiệm & Quy chuẩn Phương pháp luận *(Mục 3.3, 5.2, 5.3)*

> **Yêu cầu của thầy:**
> - **Mục 3.3:** *"Cố định seed; tách tập instance dùng để chỉnh tham số và tập dùng để báo cáo. Thuật toán ngẫu nhiên chạy ≥ 30 lần/instance ... báo cáo median + IQR hoặc mean ± CI 95%. Kết luận 'A tốt hơn B' phải kèm kiểm định phi tham số (Wilcoxon / Mann–Whitney). ... Ghi cấu hình phần cứng, phiên bản thư viện, thời gian chạy và bộ nhớ đỉnh."*
> - **Mục 5.3:** *"Python 3.10+ hoặc C++17 ... lõi thuật toán phải tự cài; mã của tác giả chỉ dùng để đối chiếu. So runtime giữa các ngôn ngữ khác nhau: nêu rõ và bổ sung đại lượng độc lập ngôn ngữ (số collision check, số node mở rộng). ... Có unit test cho các thành phần lõi."*

**Đáp ứng của nhóm:**
- **Phần cứng & Môi trường ([hardware.json](../benchmarks/results/hardware.json)):** CPU `11th Gen Intel(R) Core(TM) i5-1135G7 @ 2.40GHz`, RAM `5.8 GB`, Linux WSL2 (`glibc 2.39`), biên dịch C++17 (`-O3`), chạy tuần tự (`max_workers: 1`), đo Peak RSS từng lượt bằng `/usr/bin/time`.
- **Độ sạch dữ liệu & Log chạy:** Tổng cộng **1.968 lượt chính thức** (`1.818` lượt One-Shot MAPF ở E1–E3 + `150` lượt Lifelong MAPD ở E4); log chạy (`task-1363`, `task-1370`) có `0` lỗi và `0` cảnh báo. Toàn bộ **1.721/1.721** lượt giải được (`solved = 1`) đều đạt `validated = True` (**100%** qua validator độc lập 5 luật va chạm), `0` lượt fail bị gán nhầm `validated = True`, và `soc_mismatch = 0`.
- **Unit test & Tách tập Tuning/Reporting:**
  - Cả 3 thành viên pass 100% unit test (`tv1` ctest 2/2, `tv2_tests` 4/4, `tv3_tests`, `test_tv3.py` 3/3 — xem [phase1_tests.log](../benchmarks/results/compare/phase1_tests.log)).
  - Tập chỉnh tham số `random-32-32-20-random-2.scen` tách biệt hoàn toàn với tập báo cáo `*-random-1.scen` ([README_phase2.md](../benchmarks/results/compare/README_phase2.md)): tại $N=50$ trên `random-2`, `tv1_pibt` khớp `pibt2_pibt` (100% SR, `0.333 ms` vs `1.000 ms`, gap `1.552%`, $p_{\text{SoC}} = 0.310$); `tv2_lacam` khớp `lacam3_lacam_swap` (100% SR ở cả $N=50, 100$).
- **Thống kê chuẩn:** E1–E3 chạy **30 seed/instance** (EECBS tất định 1 seed), báo cáo **Median ± IQR** (lượt timeout tính fail vào SR, loại khỏi median runtime), mọi so sánh đều kèm **Mann–Whitney U hai phía** ($\alpha = 0.05$).

---

## 2. Mở rộng Quy mô 100–1.000 Agent & Ba Phân tầng Giải thuật *(Mục 3.1, 4.3 Tối thiểu — E1)*

> **Yêu cầu của thầy (Mục 4.3 — Chủ đề 10, Yêu cầu tối thiểu):**
> *"Cài PIBT và LaCAM hoặc LNS rút gọn; so với EECBS trên ≥ 2 bản đồ, 100–1.000 agent; báo cáo success rate, runtime, sum-of-costs / lower bound, đường chất lượng theo thời gian."*

**Đáp ứng của nhóm:** Nhóm tự cài C++17 **PIBT (+Swap)** (`tv1_pibt`) và **LaCAM** (`tv2_lacam`), đối chiếu với **EECBS** ($w=1.2$) và **LaCAM\*** (`lacam3_lacam_star_t10`, ngân sách 10 s) trên 2 bản đồ `empty-48-48` ($\rho_{\max} = 43.40\%$) và `random-64-64-20` ($\rho_{\max} = 30.58\%$), $N \in \{100, 200, 400, 600, 800, 1000\}$ (**1.092 lượt**, xem [report_metrics.md §1.1](../benchmarks/results/report_metrics.md)).

| Bản đồ | $N$ | Solver | SR (%) | Init / Total (ms) | SoC / LB | Peak Mem (MB) | Iter / HL Nodes |
|---|---:|---|---:|---:|---:|---:|---:|
| `empty-48-48` | 100 | `tv1_pibt` / `tv2_lacam` / `lacam3*` / `eecbs` | 100 / 100 / 100 / 100 | 1.0 / 3.4 / 26.0 (10.2s) / 25.8 | 1.084 / 1.095 / 1.013 / 1.005 | 5.1 / 6.8 / 141.3 / 8.2 | 75 / 75 / 111840 / 1 |
| `empty-48-48` | 600 | `tv1_pibt` / `tv2_lacam` / `lacam3*` / `eecbs` | 100 / 100 / 100 / 100 | 9.8 / 24.8 / 407.0 (10.0s) / 2517.5 | 1.573 / 1.571 / 1.120 / 1.125 | 10.4 / 21.5 / 128.7 / 93.4 | 80 / 80 / 14054 / 76 |
| `empty-48-48` | 1000 | `tv1_pibt` / `tv2_lacam` / `lacam3*` / `eecbs` | **40.0 / 100 / 100 / 0.0** | 34.0 / 69.4 / 1253.0 (10.0s) / — | 2.090 / 2.097 / 1.774 / — | 79.4 / 34.6 / 124.6 / 341.1 | 110 / 128 / 7206 / — |
| `random-64-64-20` | 400 | `tv1_pibt` / `tv2_lacam` / `lacam3*` / `eecbs` | **26.7 / 100 / 100 / 100** | 7.7 / 24.8 / 206.0 (10.1s) / 1017.0 | 1.448 / 1.466 / 1.158 / 1.115 | 37.1 / 24.5 / 178.7 / 40.1 | 112 / 136 / 28164 / 45 |
| `random-64-64-20` | 600 | `tv1_pibt` / `tv2_lacam` / `lacam3*` / `eecbs` | **13.3 / 100 / 100 / 0.0** | 13.6 / 42.6 / 586.5 (10.0s) / — | 1.660 / 1.677 / 1.356 / — | 53.6 / 35.4 / 167.2 / 238.3 | 119 / 173 / 16912 / — |
| `random-64-64-20` | 1000 | `tv1_pibt` / `tv2_lacam` / `lacam3*` / `eecbs` | **0.0 / 100 / 100 / 0.0** | — / **143.5** / 2401.5 (10.0s) / — | — / 2.460 / **1.966** / — | 86.7 / **63.8** / 122.1 / 244.3 | — / 581 / 6118 / — |

- **Nhận định 3 phân tầng rõ rệt** (minh họa tại [success_rate_exp1_scalability__empty-48-48.png](../benchmarks/results/plots/success_rate_exp1_scalability__empty-48-48.png), [success_rate_exp1_scalability__random-64-64-20.png](../benchmarks/results/plots/success_rate_exp1_scalability__random-64-64-20.png), [suboptimality_exp1_scalability__empty-48-48.png](../benchmarks/results/plots/suboptimality_exp1_scalability__empty-48-48.png), [suboptimality_exp1_scalability__random-64-64-20.png](../benchmarks/results/plots/suboptimality_exp1_scalability__random-64-64-20.png)):
  1. **EECBS ($w=1.2$)** đạt chất lượng sát cận dưới nhất khi giải được (`SoC/LB = 1.005–1.125`), nhưng **rơi thẳng xuống 0% SR** do chạm timeout 10 s từ $N \ge 800$ (`empty-48-48`) và $N \ge 600$ (`random-64-64-20`).
  2. **PIBT tự cài (`tv1_pibt`)** nhanh nhất tuyệt đối (`1.0–34.0 ms`), giải 100% tới $N=600$ trên `empty`, nhưng mất ổn định khi mật độ/vật cản tăng (`40%` ở `empty` $N=1000$; `26.7% → 0%` ở `random-64` $N=400..1000$).
  3. **LaCAM tự cài (`tv2_lacam`)** đạt **100% SR trên toàn bộ 360/360 lượt E1** tới $N=1.000$ chỉ trong `69.4–143.5 ms` và `34.6–63.8 MB` RAM; còn **LaCAM\*** (`lacam3_lacam_star_t10`) giữ 100% SR và tinh chỉnh anytime kéo giảm mạnh `SoC/LB` so với `tv2_lacam` (từ `2.097 → 1.774` trên `empty` $N=1000$ và `2.460 → 1.966` trên `random-64` $N=1000$, đều có $p = 3.02 \times 10^{-11}$).

---

## 3. Kiểm chứng Lý thuyết: Reachability vs Incompleteness, Completeness & Anytime *(Mục 3.2.1, 3.2.2, 4.3)*

> **Yêu cầu của thầy:**
> - **Mục 3.2.2:** *"Tính đúng: mã giả, bất biến, điều kiện dừng; loại đảm bảo..."*
> - **Mục 4.3:** *"Tính reachability của PIBT và vì sao PIBT không complete; completeness của LaCAM, eventual optimality của LaCAM\*."*

- **Hai cơ chế thất bại đối nghịch (EECBS vs PIBT):** Trên toàn bộ các lượt `solved = 0` trong log:
  - `EECBS` thất bại ở `10.001.0–10.022.6 ms` (chạm trần 10 s) và tiêu tốn `238.3–341.1 MB` RAM — hệ quả tất yếu của bài toán MAPF tối ưu là **NP-hard** (Yu & LaValle, AAAI 2013).
  - Ngược lại, `tv1_pibt` thất bại chỉ sau **`28.1–1.057.5 ms` (chưa tới 1,1 s!)** — nó không hết thời gian CPU mà chạy kịch trần `max_timestep = 2.000/3.000` bước rồi dừng. Đây là bằng chứng thực nghiệm trực tiếp cho tính **không đầy đủ (incompleteness)** của PIBT: dù mỗi bước đều thỏa *reachability* (agent ưu tiên cao nhất chắc chắn tiến về đích trong $\le \text{diam}(G)$ bước), các agent đã tới đích có thể bị đẩy ra lặp lại tạo **vòng lặp vô hạn (livelock/deadlock)**.
- **LaCAM đạt Completeness trên chính lõi PIBT:** `tv2_lacam` gọi trực tiếp lõi `pibt` của `tv1` để sinh cấu hình kế, nhưng bọc thêm ngăn xếp **DFS + ràng buộc LNode + bảng băm Zobrist** trên không gian cấu hình hữu hạn $|V|^N$. Kết quả: **100% SR** trên toàn bộ E1 và giải sạch `N=100` trên tập `random-2` nơi PIBT đạt 0%. Đáng chú ý, trên bản đồ thoáng (`empty` $N \le 600$), cột `Median Iter/HL Nodes` của `tv2_lacam` **bằng đúng `Makespan`** (`75, 75, 80, 80`, $p_{\text{SoC}}(\text{tv1 vs tv2}) \in [0.12, 1.00]$ không khác biệt) — tức `0` lần quay lui; chỉ khi nghẽn nặng (`random-64` $N=1000$: `makespan = 362.5` vs `iter = 581`), cơ chế backtrack mới kích hoạt để phá deadlock.
- **Eventual Optimality của LaCAM\* & Lưu ý thang đo (`SoL` vs `SoC`):** Trên biểu đồ [anytime_convergence.png](../benchmarks/results/plots/anytime_convergence.png) (dùng thang nội bộ `SoL/LB` của `lacam3`, xem [METRICS.md §4](../METRICS.md#4-đường-anytime-và-bẫy-soc-vs-sol)), đường cong giảm đơn điệu có ý nghĩa thống kê ở mật độ vừa/lớn: `random-32-32-20` $N=200$ giảm từ `1.3541 → 1.3207` ($p = 2.19 \times 10^{-8}$), `empty-48-48` $N=1000$ giảm `1.4567 → 1.4466` ($p = 1.44 \times 10^{-6}$), và `random-64-64-20` $N=1000$ giảm `1.6181 → 1.5995` ($p = 4.31 \times 10^{-8}$). Phần lớn mức cải thiện diễn ra trong 1–2 giây đầu, và tuyệt đối không so chéo `SoL` với `SoC` cuối.

---

## 4. Độ phức tạp Log–Log, Profiling & Đại lượng Độc lập Phần cứng *(Mục 3.2.3, 3.2.4, 5.3)*

> **Yêu cầu của thầy:**
> - **Mục 3.2.3–3.2.4:** *"thời gian và bộ nhớ (worst-case, mỗi vòng lặp), gắn với cấu trúc dữ liệu... đồ thị log–log runtime theo kích thước bài toán, so với độ phức tạp lý thuyết; profiling phần tốn thời gian nhất."*
> - **Mục 5.3:** *"bổ sung đại lượng độc lập ngôn ngữ (số collision check, số node mở rộng)."*

- **Kiểm chứng Log–Log ($T \propto N^\alpha$):** Với `DistTable` tính trước bằng Backward BFS và mỗi bước PIBT/LaCAM tốn $O(N \log N + N\Delta)$ ($\Delta \le 5$), thời gian tổng $T_{\text{cpu}} \propto T \cdot N \log N$ có bậc thực nghiệm gần $1.3\text{–}1.5$. Kết quả hồi quy trên E1 ([runtime_loglog_exp1_scalability__empty-48-48.png](../benchmarks/results/plots/runtime_loglog_exp1_scalability__empty-48-48.png), [runtime_loglog_exp1_scalability__random-64-64-20.png](../benchmarks/results/plots/runtime_loglog_exp1_scalability__random-64-64-20.png)) khớp sát lý thuyết:
  - `tv1_pibt`: $\alpha = 1.454$ ($R^2 = 0.9800$, `empty`) và $\alpha = 1.323$ ($R^2 = 0.9866$, `random-64`).
  - `tv2_lacam`: $\alpha = 1.287$ ($R^2 = 0.9800$, `empty`) và $\alpha = 1.455$ ($R^2 = 0.9755$, `random-64`).
  - `lacam3_lacam_star_t10` (init time): $\alpha = 1.691$ và $1.855$ ($R^2 \ge 0.9719$).
  - `eecbs`: $\alpha = 2.473$ (`empty`), $2.520$ (`random-64`) và vọt lên **$\alpha = 4.564$** trên `room-64-64-8` ([runtime_loglog_exp3_gap__room-64-64-8.png](../benchmarks/results/plots/runtime_loglog_exp3_gap__room-64-64-8.png)).
  - *Lưu ý kỹ thuật:* Trên [runtime_loglog_exp3_gap__random-32-32-10.png](../benchmarks/results/plots/runtime_loglog_exp3_gap__random-32-32-10.png), `tv1_pibt` có $\alpha = 0.000$ vì thời gian thật (`0.1 → 0.2 → 0.3 ms`) nhỏ hơn ngưỡng sàn chống nhiễu `0.5 ms` trong công thức $\log_{10}(\max(T, 0.5))$.
- **Profiling 1 instance đại diện (`random-64-64-20`, $N=400$, seed 1 — [tv2_profile_random-64-64-20_N400.profile.txt](../benchmarks/results/compare/tv2_profile_random-64-64-20_N400.profile.txt)):**

| Thành phần (`tv2_lacam --profile`) | Thời gian (ms) | Tỷ trọng (%) | Chỉ số độc lập phần cứng (E1/Profile) |
|---|---:|---:|---|
| `BFS/Init` (Backward BFS `DistTable`) | `85.402` | **48.71%** | Tổng `HNodes = 123`, `LNodes = 675`, `iterations = 130` |
| `Hash/Set` (Zobrist hashing & tra cứu `EXPLORED`) | `49.708` | **28.35%** | `pibt_calls = 51.992`, `backtracks = 90`, `swap_triggers = 11` |
| `PIBT` (Sinh cấu hình kế theo đệ quy) | `35.484` | **20.24%** | Tổng thời gian gồm init: `175.333 ms` (`runtime_ms = 89.91 ms`) |
| `Alloc` + `Other` | `4.739` | **2.70%** | Peak RSS E1 của `tv1/tv2`: `4.1–86.7 MB` (vs `EECBS`: `341.1 MB`) |

---

## 5. Phân tích Thiết kế: Ablation Swap Trick & Độ nhạy Ngân sách *(Mục 3.2.5 — E2)*

> **Yêu cầu của thầy (Mục 3.2.5):**
> *"ít nhất một lựa chọn thiết kế (heuristic, chiến lược lấy mẫu, tham số metaheuristic) được phân tích bằng ablation và độ nhạy tham số."*

- **E2a — Ablation Swap Trick (`tv1_pibt` vs `tv1_pibt_swap_off`, `random-32-32-20`, 270 lượt):**
  - Trên bản đồ nhiều ngõ cụt/hành lang hẹp (`20` ô bậc 1, `161` ô bậc 2), bật `--swap on` cứu Success Rate từ **`3.3% → 100.0%`** ($N=50$) và **`13.3% → 100.0%`** ($N=100$) với phụ phí thời gian chỉ `0.1 ms` (`0.8 ms` vs `0.7 ms`, $p = 8.14 \times 10^{-3}$; xem [success_rate_exp2_ablation__random-32-32-20.png](../benchmarks/results/plots/success_rate_exp2_ablation__random-32-32-20.png)).
  - **Cảnh báo *Survivorship Bias* trên [suboptimality_exp2_ablation__random-32-32-20.png](../benchmarks/results/plots/suboptimality_exp2_ablation__random-32-32-20.png):** Đường `no-swap` có `SoC/LB = 1.239` ($N=50$) và `1.327` ($N=100$) thoạt nhìn thấp hơn `+swap` (`1.293` và `1.348`, $p = 0.156$ không có ý nghĩa), nhưng đó là do `no-swap` chỉ sống sót ở **1/30** và **4/30 seed dễ nhất**, còn `+swap` giải trọn **30/30** kịch bản tắc nghẽn nặng. Tới $N=200$ ($\rho = 24.42\%$), cả hai đều `0.0%`, chỉ rõ giới hạn của hoán đổi cục bộ 2 robot.
- **E2b — Độ nhạy ngân sách LaCAM\* (`lacam3_lacam_star_t1` 1 s vs `t10` 10 s, 180 lượt):**
  - Cả `1 s` và `10 s` đều đạt **100% SR** ([success_rate_exp2_sensitivity__random-32-32-20.png](../benchmarks/results/plots/success_rate_exp2_sensitivity__random-32-32-20.png)). Kéo dài ngân sách gấp 10× giúp cải thiện `SoC/LB` có ý nghĩa thống kê tại $N=50$ (`1.156 → 1.145`, $p = 1.88 \times 10^{-6}$) và $N=200$ (`1.471 → 1.448`, $p = 2.76 \times 10^{-4}$; tại $N=100$: `1.171 → 1.169`, $p = 0.267$), nhưng đánh đổi ~10× thời gian và ~8.6× bộ nhớ (`23.9 MB → 205.9 MB`).

---

## 6. Phân tích Optimality Gap trên Instance Nhỏ *(Mục 3.2.6 — E3)*

> **Yêu cầu của thầy (Mục 3.2.6):**
> *"Optimality gap: so với lời giải tối ưu hoặc lower bound (A\*, ILP/MIP, relaxation) trên instance nhỏ."*

Trên **366 lượt E3** (`random-32-32-10` và `room-64-64-8`, $N \in \{10, 20, 40\}$) đối chiếu chuẩn tối ưu chính xác **`eecbs_w10`** ($w = 1.0$, xem [suboptimality_exp3_gap__random-32-32-10.png](../benchmarks/results/plots/suboptimality_exp3_gap__random-32-32-10.png) & [suboptimality_exp3_gap__room-64-64-8.png](../benchmarks/results/plots/suboptimality_exp3_gap__room-64-64-8.png)):

| Bản đồ | $N$ | `tv1_pibt` Gap vs EECBS | `tv2_lacam` Gap vs EECBS | Runtime: `tv1` / `tv2` / `eecbs_w10` (ms) |
|---|---:|---:|---:|---|
| `random-32-32-10` | 10 / 20 / 40 | **+0.40% / +4.14% / +9.95%** | **+0.92% / +4.48% / +9.83%** | `0.1–0.3` / `0.4–0.9` / `0.4–7.3 ms` |
| `room-64-64-8` | 10 / 20 / 40 | **+0.42% / +2.55% / +4.65%** | **+0.42% / +2.68% / +4.64%** | `0.2–1.3` / `0.6–4.5` / `3.5–1942.4 ms` |

- Cả `tv1_pibt` và `tv2_lacam` đều đạt **100% SR** với **Optimality Gap < 10%** (dưới **5%** trên bản đồ chia phòng `room-64-64-8`, không khác biệt thống kê về SoC giữa `tv1` và `tv2`: $p \in [0.362, 1.000]$). Tại `room-64-64-8` $N=40$, `eecbs_w10` phải mở `271` HL nodes tốn **`1.942,4 ms`**, chậm hơn `tv1_pibt` (**1.494×**) và `tv2_lacam` (**432×**).

---

## 7. Đánh giá Phần Mở rộng (Bonus +1đ): Lifelong MAPD & Tổng kết *(Mục 4.3 Mở rộng, 6.2)*

> **Yêu cầu của thầy:** *"Mở rộng (khuyến khích): Lifelong MAPF (metric throughput)..."* (Mục 4.3) · *"+1 bonus: Không bắt buộc; một hoặc nhiều hướng mở rộng, hoặc ý tưởng cải tiến có cơ sở, có phân tích và thực nghiệm chứng minh."* (Mục 6.2)

Trên **150 lượt E4** (`warehouse.map` + `.pd`, 50 bãi đỗ `e` thỏa điều kiện *well-formed* với $N \le 50$, 10 seed, 500 bước — [lifelong_throughput.png](../benchmarks/results/plots/lifelong_throughput.png)):

| $N$ | `tv3_lifelong` (Own) | `pibt2_mapd_pibt` (Ext) | `pibt2_mapd_tp` (Ext) | Mann–Whitney $p$ (`tv3` vs `tp`) |
|---:|---|---|---|---|
| 10 | `0.4580` tp / `109.13` st / `26.8 ms` | `0.4590` tp / `102.60` st / `2.0 ms` | `0.4390` tp / `116.44` st / `32.5 ms` | tp `0.0308` · st `0.0173` |
| 30 | `0.9390` tp / `32.75` st / `25.3 ms` | `0.9380` tp / `32.10` st / `4.0 ms` | `0.9030` tp / `46.02` st / `307.0 ms` | tp `3.23e-4` · st `1.83e-4` · rt `1.83e-4` |
| 50 | **`0.9540`** tp / **`24.93`** st / `26.2 ms` | `0.9520` tp / `24.61` st / `6.0 ms` | `0.9030` tp / `47.20` st / `602.0 ms` | tp **`1.76e-4`** · st **`1.83e-4`** · rt **`1.82e-4`** |

- **Khớp chuẩn tác giả:** `tv3_lifelong` (tái sử dụng trực tiếp lõi `pibt_step_ordered` của `tv1`) đạt **100% (50/50) validated**, khớp hoàn toàn về throughput với `pibt2_mapd_pibt` trên cả 5 mức $N$ (mọi $p_{\text{throughput}} \in [0.119, 0.879] > 0.05$). *(Lưu ý minh bạch: do giao tiếp JSON và tạo cache theo từng bước, runtime thô của `tv3_lifelong` `22.8–31.7 ms` chậm hơn `pibt2_mapd_pibt` `2.0–6.0 ms`, nhưng vẫn dưới 0,035 s cho cả 500 bước.)*
- **Vượt trội so với Token Passing (`pibt2_mapd_tp`):** `tv3_lifelong` thắng có ý nghĩa thống kê ở mọi $N \in \{10..50\}$; tại $N=50$ tăng throughput từ `0.903 → 0.954`, giảm **47.2%** thời gian phục vụ đơn (`47.20 → 24.93` bước/đơn) và chạy nhanh hơn **23×** (`26.2 ms` vs `602.0 ms`), vì điều phối phản xạ 1-bước tránh được việc giữ chỗ đường đi dài gây nghẽn hành lang.

### Tổng kết 5 thông điệp cốt lõi & Hạn chế (cho Chương 6 & Video 20–25 phút)
1. **Không có thuật toán "toàn năng":** `EECBS` tối ưu nhưng bùng nổ ở $N \ge 600$; `PIBT` cực nhanh nhưng bất khả hoàn chỉnh khi nghẽn; `LaCAM` cân bằng tốt nhất (100% SR tới $N=1.000$ trong `< 150 ms`, `< 65 MB`); `LaCAM*` biến đánh đổi thời gian thành chất lượng hội tụ anytime.
2. **Giá trị kiến trúc dùng chung lõi:** Một hàm lõi `PIBT` (`tv1`) khi được bọc thêm `DFS + LNode + Zobrist` (`tv2`) giải quyết được incompleteness, và khi ghép gán đơn hàng 1-bước (`tv3`) đạt throughput ngang chuẩn tác giả trong Lifelong MAPD.
3. **Swap Trick là thành phần thiết kế quyết định của PIBT:** Cứu SR từ `3.3–13.3% → 100%` trên lưới nhiều ngõ cụt với chi phí `~0.1 ms`.
4. **Nút thắt hiệu năng thực tế:** `Backward BFS DistTable` chiếm tới `48.7%` thời gian khởi tạo của LaCAM ở $N=400$, gợi mở hướng tối ưu lazy BFS theo nhu cầu.
5. **Hạn chế trung thực:** Nhóm chỉ tự cài `PIBT`, `LaCAM`, `Lifelong MAPD`; không có nghiên cứu LNS/LNS2 độc lập. Đường anytime lấy từ `external/lacam3`, nơi có thể bật refiner; vì vậy không quy chênh lệch chất lượng riêng cho lõi LaCAM. EECBS chạy 1 seed trong giới hạn `10 s` tuần tự trên máy `5.8 GB` RAM.
