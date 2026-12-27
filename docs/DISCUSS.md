# DISCUSS.md — Các điểm cần thống nhất giữa `tv1`, `tv2`, `tv3`

> **Ngày lập:** 24/11/2026 · **Người lập:** tổng hợp từ toàn bộ repo hiện tại
> **Mục đích:** gom **mọi điểm chưa chốt hoặc có nguy cơ hiểu khác nhau** giữa 3 thành viên, đặc biệt các điểm mà `tv2`/`tv3` có thể giả định khác `tv1`. Đây là tài liệu để **họp và chốt**, không phải báo cáo kỹ thuật cuối.
> **Cách dùng:** mỗi mục `Dxx` có: hiện trạng → vì sao cần chốt → phương án → đề xuất → người chịu trách nhiệm → mốc. Khi họp, ghi kết quả vào cột “Chốt” của bảng §7.
> **Trạng thái:** 🔴 chưa chốt · 🟡 đang bàn · 🟢 đã chốt · ⚪ không cần chốt (chỉ ghi nhận)
> **Nguồn đã đọc:** `PLAN.md`, `README.md`, `BENCHMARK.md`, `METRICS.md`, `src/tv1/PLAN_TV1.md`, `src/tv1/IMPLE_PIBT.md`, `src/tv2/PLAN_TV2.md`, `src/tv3/PLAN_TV3.md`, `docs/report_outline.md`, `benchmarks/config.yaml`, `benchmarks/run_all.py`, `benchmarks/analyze_and_plot.py`, `benchmarks/compare_with_reference.py`, `benchmarks/ours_stub_solver.py`, mã + test + kết quả tạm trong `src/tv1/`, `benchmarks/results/tv1_eval/`.

---

## 0. Snapshot repo tại thời điểm lập

### 0.1. Đang có gì

| Khu vực | Hiện trạng |
|---|---|
| **`src/tv1/`** | **Đã có mã**: `map_loader`, `dist_table` (+ cache), `pibt` (+ `pibt_step_constrained`), `swap_trick`, `json_io`, `main`, CMake, 5 nhóm test. Binary `src/tv1/build/pibt` được config chờ. |
| **`src/tv2/`** | Chỉ có `PLAN_TV2.md`; **chưa có mã**. |
| **`src/tv3/`** | Chỉ có `PLAN_TV3.md`; **chưa có mã**. |
| **Benchmark chính thức** | `benchmarks/run_all.py` + `benchmarks/config.yaml` (E1–E4, ~1.818 lượt). |
| **Benchmark phụ của tv1** | `benchmarks/results/tv1_eval/run_tv1_eval.py` — **3.828 lượt dự kiến**, gồm `prof_small`, `exp1`, `exp2`, `exp3`, `dist_init`; đang chạy dở, ghi `raw_records.jsonl` + `summary_all.csv`. |
| **Kết quả** | `benchmarks/results/compare/` có 2 báo cáo so `tv1_pibt`/`tv1_pibt_swap_off` vs `pibt2_pibt` (3 seed, N=10/20). `tv1_eval` đã có một phần dữ liệu nhưng **chưa phải bộ chính thức**. |
| **Git** | Nhánh hiện tại `feat/tv1`; có `feat/tv2`, `feat/tv3`, `main`. **3 commit đều của `newfrogg <giahinhnguyenle@gmail.com>`**. Nhiều file TV1 và `config.yaml` đang **untracked/modified**. |

### 0.2. Cảnh báo ngay

1. **Hai pipeline benchmark song song** (`run_all.py` chính thức và `tv1_eval/run_tv1_eval.py` phụ) đang tạo **hai bộ số khác nhau**. Nếu không chốt nguồn, báo cáo sẽ trộn số.
2. **TV1 đang chạy với `--dist-init on` mặc định** (khởi tạo priority theo khoảng cách), trong khi **PIBT gốc Algorithm 1 khởi tạo priority bằng \(\epsilon_i\)**. Đây là khác biệt thuật toán, không chỉ là tham số phụ.
3. **`validated` đang mang hai nghĩa**: `run_all.py` chỉ coi là validated khi `solved=true`; `tv1_eval` coi trajectory partial của lượt unsolved cũng `validated=true`.
4. **`ll_nodes`/`search_iterations` đang mang nghĩa khác nhau** giữa TV1 (số bước, số lần gọi PIBT) và LaCAM/EECBS (số node tìm kiếm).
5. **Git chưa đáp ứng mục 6**: mọi commit hiện do một tài khoản; cần cấu hình và commit riêng từng thành viên.
6. **TV2/TV3 chưa có mã**, nên interface TV1 mới chỉ được test bằng `tv_header_smoke`, chưa được dùng thật.

---

## 1. Các quyết định đã chốt (không mở lại, chỉ cần lan truyền)

### 1.1. Từ `PLAN.md` / `PLAN_TV*.md`

| # | Quyết định | Ghi chú |
|---|---|---|
| P1 | 3 thành viên, C++17; `tv1` PIBT, `tv2` LaCAM, `tv3` Lifelong + thống kê | Đã có tên và nhánh |
| P2 | Không tự cài LaCAM\*; anytime lấy từ `external/lacam3`. Không nghiên cứu LNS/LNS2 độc lập; giữ refiner trong ngữ cảnh LaCAM3. | Giữ nguyên |
| P3 | Timeout **10 s/lượt**; thuật toán ngẫu nhiên **30 seed**; EECBS **1 seed** | Giữ nguyên |
| P4 | Tuning trên `random-2`, báo cáo trên `random-1` | Cần ghi bằng chứng tuning (xem D14) |
| P5 | Thống kê: **median ± IQR**, **Mann–Whitney U** hai phía \(\alpha=0{,}05\), **log–log \(\alpha,R^2\)** | Giữ nguyên |
| P6 | Không đọc mã `external/*/src/` khi cài lõi; chỉ chạy binary đối chiếu | Giữ nguyên |
| P7 | Báo cáo PDF + video 20–25 phút + Git commit riêng từng thành viên | Chưa đạt Git (D24) |

### 1.2. Từ `src/tv1/IMPLE_PIBT.md` (15 câu đã chốt)

| # | Chốt | Ghi chú |
|---|---|---|
| Q1 | PIBT cơ bản dẫn paper **2022**; swap dẫn paper **2023 §4.2/Algorithm 4** | Sửa `PLAN_TV1.md` (D23) |
| Q2 | Cài **detector hai bước mô phỏng** như paper 2023 | Detector vẫn là heuristic |
| Q3 | Chỉ **Algorithm 1 + swap extension**; không cài PIBT+/PIBT-MAPD trong tv1 | TV3 tự dùng core PIBT |
| Q4 | `Config` mang `pos` + `priority` + `epsilon` | Priority persist |
| Q5 | `use_swap` là **tham số riêng** của `pibt_step` | **Note:** giữ để tv2 dùng lại; xem D03/D04 |
| Q6 | Cache `DistTable` theo goal | Xem D09 |
| Q7 | Toạ độ `(x,y)=(col,row)`, `grid[y][x]` | Giữ nguyên |
| Q8 | `max_timestep` bắt buộc; timeout mềm; trajectory tối đa `max_timestep+1` | Xem D08 |
| Q9 | Unsolved → xuất **partial trajectory** | Xem D06 |
| Q10 | `runtime_ms` = vòng lặp; `init_ms` optional | **Note: xem lại sau** cách wire vào `run_all` (D05/D07) |
| Q11 | CLI thắng JSON | Giữ nguyên |
| Q12 | Test Deadlock gồm **cả livelock hành lang và deadlock ngõ cụt** | Đã có fixture |
| Q13 | 100 lượt validity = 100 seed trên cấu hình nhỏ | Đã có test |
| Q14 | CMake + CTest | Đã có |
| Q15 | Library `pibt_step` mặc định `use_swap=false`; binary/config bật `on` cho `tv1_pibt` | Binary hiện mặc định `true`; cần ghi rõ |

> **Việc cần làm:** các quyết định Q5, Q8–Q10, Q15 mới được ghi trong `IMPLE_PIBT.md`, **chưa được TV2/TV3 xác nhận**, và một số đang **khác mã hiện tại**. Đây là lý do các mục D02–D10 tồn tại.

---

## 2. Ma trận interface thực tế (TV1 cung cấp gì, TV2/TV3 cần gì)

### 2.1. API PIBT hiện có

| Thành phần | Hiện có trong `src/tv1` | TV2 cần | TV3 cần | Trạng thái |
|---|---|---|---|---|
| `Map`, `Cell` | `map_loader.h`; `(x,y)`, `grid[y][x]`, `neighbors`, `degree` | Đọc map | Đọc map + `.pd` riêng | 🟢 nền tảng |
| `DistTable` | BFS ngược, `INF`, `dist(cell)` | Khoảng cách cho PIBT low-level | Đổi goal liên tục | 🟡 cần contract cache (D09) |
| `DistTableCache` | Cache theo goal, `shared_ptr` | Có thể dùng | Rất cần | 🟡 chưa chốt lifecycle |
| `Config` | `pos`, `priority`, `epsilon` | Cần priority đúng | Cần priority + task priority | 🟡 thiếu priority override (D10) |
| `pibt_step(map, dist_tables, cur, rng, use_swap, stats)` | 6 tham số; trả `Config` | Cần làm low-level | Cần làm low-level | 🟢 có, nhưng TV2 chưa xác nhận |
| `pibt_step_constrained(..., constrained_next, ...)` | Pre-assign constraint, trả `bool` | **Rất cần cho LaCAM** | Có thể dùng | 🔴 chưa có contract (D03) |
| `StepStats` | `pibt_calls`, `backtracks`, `swap_triggers`, `swap_pulls` | Profiler | Log | 🟡 nghĩa field chưa chốt (D07) |
| `make_initial_config(..., dist_init)` | `dist_init=true` mặc định | Cần biết dùng gì | Cần biết dùng gì | 🔴 khác paper (D02) |

### 2.2. JSON one-shot (E1–E3)

**Input hiện tại** (`run_all.run_json_command`):

```json
{"map","width","height","grid","starts","goals","seed","time_limit_sec","max_timestep"}
```

**Output TV1 hiện tại** (nhiều hơn contract tối thiểu):

```json
{"solved","runtime_ms","init_ms","total_ms","sum_of_costs","makespan",
 "lower_bound","search_iterations","ll_nodes","swap_triggers","swap_pulls",
 "backtracks","profile_ms":{"bfs","pibt","hash","rewire"},"trajectory"}
```

**Consumer thực tế:**
- `run_all.py` đọc: `solved`, `runtime_ms`, `sum_of_costs`, `makespan`, `trajectory`, optional `lower_bound`, `anytime_trace`, `profile_ms`.
- `run_all.py` **không đọc** `init_ms`, `total_ms`, `search_iterations`, `ll_nodes`, `swap_*`, `backtracks` (chúng chỉ được giữ nếu có trong raw JSON, nhưng summary fields cần kiểm tra).
- `analyze_and_plot.py` đọc `summary.csv` với các cột cố định.

**Cần chốt:** trường nào là **bắt buộc**, trường nào **optional**, nghĩa từng trường (D05/D07).

### 2.3. JSON lifelong (bonus)

**Input hiện tại** (`run_lifelong_json_command`):

```json
{"map","width","height","grid","num_agents","seed",
 "task_frequency","task_num","max_timestep","time_limit_sec"}
```

**Output kỳ vọng:**

```json
{"solved","runtime_ms","starts","tasks_finished","throughput",
 "service_time","trajectory"}
```

- Solver tự chọn `starts` từ 50 ô `e` và báo lại.
- `run_all.py` validate trajectory với `goals=None`; không kiểm tra `starts` có nằm trong `e` hay không.
- `run_all.py` **tin** `throughput`/`service_time` nếu solver báo; chỉ fallback `tasks_finished/(len(traj)-1)`.
- Hợp đồng này **chưa được TV3 xác nhận**, và **khác** cách external `pibt2_mapd` tính throughput/service time.

**Cần chốt:** D17–D20.

### 2.4. Nghĩa các trường metric

| Trường | TV1 hiện tại | External/LaCAM/EECBS | Vấn đề |
|---|---|---|---|
| `runtime_ms` | Vòng lặp PIBT, **không gồm** init | `pibt2`: gồm BFS; `lacam3`: gồm init; EECBS: CPU time | So log–log/median lệch (D05/D22) |
| `init_ms` | Map + DistTable + Config | Không có / khác | `run_all` không đọc (D05) |
| `total_ms` | init + loop | Không có | Cần định nghĩa chung |
| `search_iterations` | **Số timestep** của PIBT | LaCAM: số vòng search; EECBS: high-level expanded | Cùng tên, khác nghĩa (D07) |
| `ll_nodes` | **Tổng số lần gọi PIBT** | LaCAM: low-level node; EECBS: low-level generated | Không so được (D07) |
| `profile_ms.bfs` | **= init_ms** | LaCAM: thời gian BFS thật | Sai nghĩa (D07) |
| `profile_ms.pibt` | **= runtime_ms** | LaCAM: thời gian PIBT thật | Sai nghĩa (D07) |
| `lower_bound` | Tổng dist(start,goal) từ DistTable | EECBS/Lacam có LB riêng | Cần thống nhất cách tính |
| `validated` | `run_all`: chỉ khi solved; `tv1_eval`: partial cũng true | Chỉ khi solved | Hai nghĩa (D06) |

---

## 3. Các điểm cần thảo luận và chốt

### 3.1. Nhóm A — Chặn P0/P1 (interface & thuật toán)

#### D01 — Chọn pipeline benchmark chính thức

**Trạng thái:** 🔴
**Hiện trạng:**
- `benchmarks/run_all.py` + `config.yaml`: bộ **chính thức**, 1.818 lượt, solver set E1 = `tv1_pibt`, `tv2_lacam`, `lacam3_lacam_star_t10`, `eecbs`.
- `benchmarks/results/tv1_eval/run_tv1_eval.py`: bộ **phụ**, 3.828 lượt, thêm `pibt2_pibt`, `lacam3_lacam_swap`, `lacam3_lacam_noswap`, `tv1_pibt_swap_off`, `prof_small`, `dist_init`, và dùng `--dist-init on` cho mọi lượt TV1.
- `analyze_and_plot.py` chỉ đọc `benchmarks/results/summary.csv` (do `run_all.py` sinh), **không đọc** `tv1_eval/summary_all.csv`.

**Vì sao cần chốt:** nếu báo cáo lấy số từ `tv1_eval` nhưng hình/ bảng lấy từ `analyze_and_plot.py`, số sẽ không khớp; ngược lại sẽ mất các baseline/profiling mà TV1 đã chạy.

**Phương án:**
- (A) `run_all.py` là **nguồn chính thức duy nhất**; `tv1_eval` chỉ là **pilot/profiling/appendix**, không dùng số trong bảng chính.
- (B) Chuyển `tv1_eval` thành chính thức, cập nhật `config.yaml`, `analyze_and_plot.py`, `summary.csv`.
- (C) Merge các thí nghiệm độc đáo của `tv1_eval` vào `config.yaml` (ví dụ `dist_init`, profiling) rồi chạy lại bằng `run_all.py`.

**Đề xuất:** **(A) + (C)** — giữ `run_all.py` làm nguồn chính; đưa `dist_init`/profiling thành experiment phụ trong config nếu cần; archive `tv1_eval` như bằng chứng pilot.
**Owner:** `tv2` (experiments) + `tv3` (stats) + `tv1` (dữ liệu).
**Mốc:** trước khi chạy E1 chính thức.

---

#### D02 — Priority khởi tạo: PIBT gốc (\(\epsilon_i\)) hay PIBT+ (khoảng cách)?

**Trạng thái:** 🔴
**Hiện trạng:**
- `src/tv1/pibt.h`: `make_initial_config(..., bool dist_init = true)`.
- `src/tv1/pibt.cpp`: nếu `dist_init` thì `priority[i] = dist(start_i, goal_i) + epsilon_i`; nếu không thì `epsilon_i`.
- `src/tv1/main.cpp`: mặc định `use_dist_init = true`; có cờ `--dist-init on/off` (không có trong `config.yaml`).
- `run_tv1_eval.py`: mọi lượt TV1 dùng `--dist-init on`; có thêm ablation `tv1_pibt_dist_off`.
- Paper 2022, **Algorithm 1**: khởi tạo \(p_i \leftarrow \epsilon_i\). Paper 2022, **Algorithm 2 (PIBT+)**: dùng priority ban đầu theo khoảng cách để dễ cho complement solver.

**Vì sao cần chốt:** đây là **khác biệt thuật toán**, ảnh hưởng trực tiếp đến:
- Kết quả so với `pibt2_pibt` (bản gốc dùng \(\epsilon_i\));
- Câu chuyện “PIBT” trong báo cáo (nếu dùng distance init thì nên gọi là **PIBT+ initialization** hoặc một biến thể, không phải Algorithm 1 thuần);
- Kết quả E1/E2/E3 hiện tại của TV1.

**Phương án:**
- (A) **Mặc định `dist_init=false`** cho `tv1_pibt` chính thức; giữ `dist_init=true` như một biến thể/ablation riêng (`tv1_pibt_dist_init`) trong appendix.
- (B) Giữ `dist_init=true` cho chính thức, ghi rõ trong báo cáo là “PIBT+ initialization”, và giải thích lý do.
- (C) Chạy cả hai như hai solver, báo cáo cả hai.

**Đề xuất:** **(A)** — bám paper 2022 Algorithm 1; nếu muốn giữ kết quả tốt của distance init, đưa vào mục “biến thể PIBT+ initialization” như ablation.
**Owner:** `tv1` + `tv2` (low-level LaCAM) + `tv3`.
**Mốc:** trước khi chốt số E1/E2.

---

#### D03 — Hợp đồng `pibt_step_constrained` cho LaCAM

**Trạng thái:** 🔴
**Hiện trạng:**
- `src/tv1/pibt.h` có overload:
  ```text
  bool pibt_step_constrained(map, dist_tables, cur, constrained_next, rng, out, use_swap, stats)
  ```
- `constrained_next[i] = (-1,-1)` nghĩa là không ràng buộc; cell khác là **pre-assign cứng**.
- `apply_constraints` trả `false` nếu constraint không hợp lệ/va chạm; `run_impl` có `constrained_failed_` khi agent bị đẩy vào thế không thể đi.
- `PLAN_TV2.md` chỉ nói “dùng `pibt_step`”, không nhắc overload này.

**Vì sao cần chốt:** LaCAM cần **sinh cấu hình kế tiếp dưới ràng buộc** (constraint từ LNode). Nếu TV2 không dùng đúng overload, LaCAM sẽ không complete hoặc phải tự viết lại PIBT.

**Phương án:**
- (A) TV2 dùng `pibt_step_constrained`; `false` = **không thể thỏa constraint**, TV2 phải quay lui/expand nhánh khác. Constraint là **hard**.
- (B) TV2 dùng `pibt_step` thường rồi tự lọc/retry; đơn giản hơn nhưng có thể mất completeness.
- (C) TV1 thêm API riêng `generate_successor(constraints)` trả về danh sách/optional, gần paper hơn.

**Đề xuất:** **(A)**, kèm test chung TV1–TV2:
- Constraint rỗng → giống `pibt_step`;
- Constraint hợp lệ → agent đi đúng;
- Constraint va chạm → `false`, không crash;
- Constraint làm agent khác kẹt → `false`.
**Owner:** `tv2` + `tv1`.
**Mốc:** cuối P0 / đầu P1.

---

#### D04 — `use_swap` cho LaCAM và TV3

**Trạng thái:** 🔴
**Hiện trạng:**
- `pibt_step` mặc định `use_swap=false`; binary `pibt` mặc định `--swap on`; `config.yaml` đặt `tv1_pibt` = on, `tv1_pibt_swap_off` = off.
- Paper 2023, LaCAM dùng **PIBT with swap (Algorithm 4)** làm configuration generator.
- `PLAN_TV2.md` không nói rõ LaCAM tự cài dùng swap hay không.
- `PLAN_TV3.md` dùng core PIBT; chưa nói swap.

**Vì sao cần chốt:** nếu TV2 gọi `pibt_step` mặc định `false`, LaCAM sẽ khác paper 2023 và dễ livelock; nếu TV3 bật swap, chi phí mỗi bước tăng.

**Phương án:**
- (A) TV2 **luôn** `use_swap=true` (đúng paper 2023); TV3 bật/tắt tùy thí nghiệm, mặc định `true` cho MAPD.
- (B) TV2/TV3 đều `false` để bám PIBT 2022; chỉ TV1 ablation bật.
- (C) Cấu hình theo solver/experiment.

**Đề xuất:** **(A)** cho LaCAM; TV3 dùng `true` cho MAPD và ghi rõ; TV1 giữ ablation on/off.
**Owner:** `tv2` + `tv3` + `tv1`.
**Mốc:** trước P1.

---

#### D05 — Đồng hồ: timeout có gồm init không? `runtime_ms` là gì?

**Trạng thái:** 🔴
**Hiện trạng:**
- `src/tv1/main.cpp`: `t_total_start` đặt **trước** init; timeout kiểm tra `elapsed >= time_limit_sec` tính **cả init**.
- `init_ms` đo map + DistTable + Config; `runtime_ms` chỉ vòng lặp; `total_ms = init + loop`.
- `run_all.py` kill process ở `time_limit_sec + 10`; nếu binary tự dừng muộn hơn `time_limit`, vẫn có thể bị kill.
- `METRICS.md` nói code tự cài nên tách `init_ms`/`runtime_ms`, nhưng `run_all.py` hiện **không đọc** `init_ms`.

**Vì sao cần chốt:** “giải trong 10 s” phải nhất quán giữa 3 solver. Nếu TV1 tính init vào timeout còn TV2/TV3 không, SR và runtime không so được.

**Phương án:**
- (A) **10 s là ngân sách tổng** (init + planning); báo cáo cả `init_ms`, `runtime_ms`, `total_ms`; mọi solver tự dừng khi tổng vượt.
- (B) 10 s chỉ cho planning; init không tính; báo cáo riêng.
- (C) Chỉ báo `runtime_ms` (loop) và dùng wall timeout bên ngoài.

**Đề xuất:** **(A)** — đúng nghĩa “thời gian giải” và công bằng; `runtime_ms` vẫn là loop để phân tích riêng, `total_ms` dùng cho log–log/so sánh tổng.
**Owner:** `tv3` (pipeline) + cả nhóm.
**Mốc:** trước E1.

---

#### D06 — `validated` cho lượt unsolved / partial trajectory

**Trạng thái:** 🔴
**Hiện trạng:**
- `run_all.py`:
  ```python
  validated = declared_solved and bool(traj) and validate_trajectory(..., goals, traj)
  ```
  → unsolved luôn `validated=False`.
- `run_tv1_eval.py`: nếu `declared_solved=false`, vẫn validate partial với `goals=None` và đặt `validated=True` nếu không va chạm.
- `README.md` §1.3 định nghĩa `validated` gồm **5 luật, trong đó luật 5 là tới đích**.

**Vì sao cần chốt:** nếu báo cáo ghi “validated=True” cho lượt unsolved, người đọc hiểu sai là đã giải xong; nếu dùng `validated` làm mẫu số SR, kết quả lệch.

**Phương án:**
- (A) `validated` chỉ dành cho **nghiệm đầy đủ** (5 luật, gồm tới đích). Thêm `partial_valid` cho trajectory partial.
- (B) `validated` = “trajectory không va chạm”, kể cả unsolved; thêm `full_solution` để phân biệt.
- (C) Bỏ `validated` khỏi lượt unsolved; chỉ dùng `declared_solved`.

**Đề xuất:** **(A)** — `validated` = full solution; `partial_valid` = optional; SR dùng `solved` (đã bao gồm validated). Sửa `tv1_eval`.
**Owner:** `tv3` (pipeline) + `tv1`.
**Mốc:** trước E1.

---

#### D07 — Từ điển field metric: `ll_nodes`, `search_iterations`, `profile_ms`

**Trạng thái:** 🔴
**Hiện trạng:**

| Field | TV1 | LaCAM tự cài (dự kiến) | External |
|---|---|---|---|
| `search_iterations` | số timestep PIBT | số vòng/HNode mở | EECBS high-level expanded |
| `ll_nodes` | tổng `stats.pibt_calls` | số LNode/low-level | EECBS low-level generated |
| `profile_ms.bfs` | `init_ms` | thời gian BFS | null |
| `profile_ms.pibt` | `runtime_ms` | thời gian PIBT | null |

**Vì sao cần chốt:** yêu cầu đề 3.2.4 là “số node **mọi lượt**” và profiling 1 instance; nếu bảng ghi `ll_nodes` của TV1 như “node” thì sai bản chất. Nếu so `search_iterations` giữa PIBT và LaCAM thì không cùng đơn vị.

**Phương án:**
- (A) Chuẩn hóa:
  - `solver_steps` = số bước thời gian (TV1, TV3);
  - `pibt_calls_total` / `pibt_calls_per_step` (TV1);
  - `hl_nodes`, `ll_nodes` (LaCAM/EECBS);
  - `search_iterations` chỉ dùng cho search-based (LaCAM/EECBS);
  - `profile_ms` = `{map, dist_table, pibt, hash, rewire, other}`.
- (B) Giữ tên cũ, ghi chú nghĩa theo solver trong báo cáo.
- (C) Chỉ xuất các field chung, bỏ field riêng.

**Đề xuất:** **(A)** — sửa TV1 output, `run_all` summary, `analyze_and_plot`, `report_outline`; TV2/TV3 theo cùng từ điển.
**Owner:** `tv3` + `tv1` + `tv2`.
**Mốc:** trước P2 (trước khi làm bảng kết quả).

---

#### D08 — `max_timestep` và trường hợp PIBT hết bước

**Trạng thái:** 🔴
**Hiện trạng:**
- `config.yaml`: E1 `max_timestep=3000`, E2/E3 `2000`, bonus `500`.
- TV1 dừng khi `t >= max_timestep` → `solved=0`, dù mới chạy ~215 ms (chưa hết 10 s).
- Ví dụ trong `tv1_eval`: `random-64-64-20`, N=600, seed 2: `search_iterations=3000`, `runtime_ms≈215`, `solved=0`. Đây là **hết bước**, không phải timeout.
- PIBT có thể livelock; `max_timestep` là safety cap. Nhưng cap 3000 có thể **thấp hơn** nhu cầu thực tế (bound lý thuyết \(\operatorname{diam}\cdot N\) lớn hơn nhiều).

**Vì sao cần chốt:** SR của PIBT bị giảm bởi cap, không phải do thuật toán chậm; so với LaCAM (chạy đến 10 s) là không công bằng. Báo cáo phải phân biệt **timeout**, **step-cap**, **livelock**.

**Phương án:**
- (A) Giữ cap 3000; thêm `termination_reason` (`solved`, `timeout`, `max_steps`, `unreachable`); báo cáo riêng.
- (B) Tăng cap E1 lên 10.000 hoặc 20.000; vẫn báo `termination_reason`.
- (C) Bỏ cap, chỉ dùng timeout 10 s; cần giới hạn bộ nhớ trajectory.

**Đề xuất:** **(B) + (A)** — cap đủ lớn để không cắt oan, nhưng vẫn có safety; thêm `termination_reason`. Nếu giữ 3000, phải ghi rõ trong báo cáo.
**Owner:** `tv2` (experiments) + `tv3` (metrics).
**Mốc:** trước E1.

---

#### D09 — `DistTableCache` và cập nhật goal cho TV3

**Trạng thái:** 🔴
**Hiện trạng:**
- `DistTableCache::get(goal)` cache theo goal; `build_dist_tables` tạo vector `DistTable` cho từng agent.
- TV1 one-shot: mỗi agent một goal cố định; cache hữu ích nếu trùng goal.
- TV3 lifelong: goal thay đổi liên tục khi gán/hoàn thành task; cần **đổi bảng** cho agent.
- `tv1_eval` đã đo `distinct_goals` và cache; cache có thể lớn nếu nhiều goal.

**Vì sao cần chốt:** nếu TV3 gọi `build_dist_tables` lại toàn bộ mỗi bước → init quá lớn; nếu cache không giới hạn → RAM. Cần API và chính sách.

**Phương án:**
- (A) TV3 giữ `DistTableCache` suốt episode; mỗi agent có `DistTable` hiện tại; khi task đổi goal, gọi `cache.get(new_goal)` và thay bảng của agent đó.
- (B) TV3 tự quản lý cache riêng, không dùng `DistTableCache`.
- (C) TV1 thêm `update_goal(agent, goal)` / `set_goals(vector<Cell>)` để đóng gói.

**Đề xuất:** **(A) + (C)** — thêm helper nhỏ, TV3 dùng; cache có thể clear khi vượt ngưỡng (ví dụ 302 goal của warehouse vẫn nhỏ: 302×735 ~ 222k int).
**Owner:** `tv3` + `tv1`.
**Mốc:** trước P1 TV3.

---

#### D10 — Priority cho MAPD: task-assigned vs free agent

**Trạng thái:** 🔴
**Hiện trạng:**
- `pibt_step` cập nhật priority theo **goal/không goal**: ở goal → \(\epsilon_i\), chưa ở goal → \(+1\).
- Paper 2022, **Algorithm 3 (PIBT for MAPD)** thêm quy tắc: **agent đang có task được ưu tiên cao hơn agent rảnh**, rồi mới dùng priority gốc.
- `pibt_step` hiện **không có tham số** cho priority override/task-assigned; `Config.priority` bị ghi đè đầu mỗi bước.
- `PLAN_TV3.md` nói “gán đơn cho robot rảnh theo luật 1 bước” nhưng chưa nói cách chen priority task.

**Vì sao cần chốt:** nếu TV3 chỉ dùng `pibt_step` hiện tại, MAPD sẽ **không đúng Algorithm 3**; robot rảnh có thể chắn robot đang làm task. Đây là điểm dễ khác nhau giữa TV1 và TV3.

**Phương án:**
- (A) TV3 tự viết vòng lặp MAPD và **tự điều chỉnh `Config.priority`** trước khi gọi `pibt_step`, nhưng `pibt_step` reset priority → cần cờ “don’t reset” hoặc priority bias.
- (B) TV1 thêm `priority_bias`/`task_assigned` vào `pibt_step` (hoặc `pibt_step_mapd`) để cộng priority cho task-assigned.
- (C) TV1 expose `pibt_rec`/`Config` đủ để TV3 tự cài Algorithm 3.

**Đề xuất:** **(B)** — thêm tham số optional `const std::vector<double>* priority_bias` hoặc `const std::vector<char>* task_assigned`; TV3 truyền vào. Giữ `pibt_step` cũ tương thích.
**Owner:** `tv3` + `tv1`.
**Mốc:** trước P1 TV3; cần chốt trước khi TV3 viết `assignment`.

---

### 3.2. Nhóm B — Thí nghiệm E1–E3

#### D11 — Bộ solver/baseline chính thức của E1

**Trạng thái:** 🔴
**Hiện trạng:**
- `config.yaml` E1: own `tv1_pibt`, `tv2_lacam`; anytime `lacam3_lacam_star_t10`; deterministic `eecbs` → 1.092 lượt.
- `tv1_eval` E1: thêm `pibt2_pibt`, `lacam3_lacam_swap`, `lacam3_lacam_noswap`, `tv1_pibt_swap_off`, `prof_small` (N=10..50) → 3.828 lượt.
- `BENCHMARK.md` E1 chỉ liệt kê 4 nhóm trên.

**Vì sao cần chốt:** bảng E1 có bao nhiêu cột? Có so trực tiếp PIBT own vs PIBT external không? Nếu thêm baseline, số lượt và thời gian tăng.

**Phương án:**
- (A) Giữ đúng 4 nhóm chính thức; `pibt2`/`lacam swap`/`noswap` chỉ ở **appendix đối chiếu** hoặc `compare_with_reference`.
- (B) Thêm `pibt2_pibt` vào E1 chính thức (+360 lượt) để so PIBT own vs external.
- (C) Thêm cả `lacam3_lacam_swap`/`noswap` (+720) để so LaCAM own vs external.

**Đề xuất:** **(A)** cho bảng chính; dùng `compare_with_reference.py` cho đối chiếu own-vs-external (3→30 seed) và để kết quả ở appendix. Nếu cần một cột PIBT external trong E1, chọn (B) có kiểm soát.
**Owner:** `tv2`.
**Mốc:** trước E1.

---

#### D12 — Bộ N của E2 và vai trò `room-64-64-8`

**Trạng thái:** 🔴
**Hiện trạng:**
- `BENCHMARK.md` + `config.yaml` E2: `random-32-32-20`, N = **50/100/200**, 30 seed.
- `tv1_eval` E2: N = **20/50/100/200** trên `random-32-32-20`, và ablation swap trên `room-64-64-8` N=10/20/40.
- `PLAN.md` E2 ghi 50/100/200.

**Vì sao cần chốt:** N=20 trong `tv1_eval` không có trong bảng chính; nếu báo cáo dùng N=20 thì lệch BENCHMARK. `room-64-64-8` là E3, không phải E2 chính thức.

**Phương án:**
- (A) E2 chính thức đúng 50/100/200 trên `random-32-32-20`; N=20 và room chỉ appendix.
- (B) Mở rộng E2 chính thức thêm N=20 (+90 lượt) và room (+90) — cập nhật BENCHMARK/tổng lượt.
- (C) Chỉ dùng dữ liệu N=20/room nếu chứng minh cần thiết.

**Đề xuất:** **(A)** — giữ đúng kế hoạch; dữ liệu thêm để appendix.
**Owner:** `tv1` + `tv2`.
**Mốc:** trước E2.

---

#### D13 — Chốt câu hỏi mở E3: N=40 room, LaCAM\* E3, makespan

**Trạng thái:** 🔴 (câu hỏi mở #1–#3)
**Hiện trạng:**
- `config.yaml` E3 vẫn giữ `room-64-64-8` N=40; EECBS w=1.0 mất `1,28 s` (vẫn < 10 s).
- `anytime_solvers` cho E3 đang **comment** (chưa thêm LaCAM\*; nếu thêm +180 lượt).
- `stats`/gap chỉ dùng `sum_of_costs`; makespan chưa có trong bảng gap.

**Phương án:**
- N=40: (A) giữ; (B) cắt còn N≤20; (C) giữ nhưng ghi chú runtime EECBS.
- LaCAM\* E3: (A) thêm; (B) không; (C) chỉ chạy pilot.
- Makespan: (A) bảng chính chỉ SoC, makespan appendix; (B) cả hai bảng chính; (C) bỏ.

**Đề xuất:** giữ **N=40** (1,28 s < 10 s), **thêm LaCAM\*** (đường anytime là yêu cầu đề), **SoC gap bảng chính + makespan appendix**. Cập nhật tổng lượt E3 từ 366 → 546 nếu thêm.
**Owner:** `tv2` + `tv3`.
**Mốc:** sau E3 pilot, trước P3.

---

#### D14 — Bằng chứng tuning trên `random-2`

**Trạng thái:** 🔴
**Hiện trạng:**
- `PLAN.md`/`BENCHMARK.md` yêu cầu tuning trên `random-2`, báo cáo trên `random-1`.
- `config.yaml` chỉ dùng `random-1`; repo **không có** kết quả tuning `random-2` (chỉ có file dữ liệu).
- TV1 có `dist_init` và `swap` là hai tham số cần tuning.

**Vì sao cần chốt:** đề 3.3 yêu cầu tách tập; nếu không có bằng chứng, báo cáo không đáp ứng.

**Phương án:**
- (A) Chạy một bộ nhỏ trên `random-2` cho `swap on/off` và `dist_init on/off`, ghi bảng chọn tham số vào appendix.
- (B) Chỉ ghi “dùng mặc định theo paper”, không tuning.
- (C) Tuning trên `random-1` rồi báo cáo trên `random-1` (không đúng yêu cầu).

**Đề xuất:** **(A)** — tối thiểu 2 tham số × 2 mức × 3 N × 3 seed trên `random-2`; ghi rõ kết quả chọn.
**Owner:** `tv1`.
**Mốc:** trước P2.

---

#### D15 — Seed của external: 30 seed có thực sự khác nhau?

**Trạng thái:** 🔴
**Hiện trạng:**
- `run_lacam3` truyền `-s seed`; `run_pibt2_mapf` ghi `seed` + `random_problem=0`; EECBS 1 seed.
- Với LaCAM3, seed có thể chỉ ảnh hưởng tie-break; với PIBT2, `random_problem=0` cố định đề, seed chỉ tie-break.
- Cần kiểm tra 30 seed có tạo phân bố khác nhau hay không; nếu không, Mann–Whitney với 30 mẫu giống nhau cho p=1.

**Phương án:**
- (A) Kiểm tra thực nghiệm 30 seed; nếu solver tất định, chạy 1 seed và ghi rõ, không dùng p-value.
- (B) Vẫn chạy 30 seed, coi là 30 lần lặp dù kết quả có thể trùng.
- (C) Tăng nhiễu seed bằng cách thay đổi tie-break/khởi tạo nếu solver cho phép.

**Đề xuất:** **(A)** — kiểm tra trước E1; ghi “effective n” trong báo cáo.
**Owner:** `tv2` + `tv3`.
**Mốc:** trước E1.

---

#### D16 — So PIBT own (swap on) với `pibt2_pibt` (no-swap) có công bằng?

**Trạng thái:** 🔴
**Hiện trạng:**
- `pibt2_pibt` config args `-s PIBT` (không swap).
- `tv1_pibt` config `--swap on`; `tv1_pibt_swap_off` mới là bản tương đương no-swap.
- `compare_with_reference.md` hiện so `tv1_pibt` vs `pibt2_pibt`; kết quả PASS nhưng SoC hơi khác.

**Vì sao cần chốt:** nếu báo cáo nói “PIBT own tốt hơn PIBT gốc” mà bên mình bật swap còn bên gốc không, kết luận không công bằng.

**Phương án:**
- (A) So `tv1_pibt_swap_off` vs `pibt2_pibt` là **so chính**; `tv1_pibt` (swap on) là **cải tiến** so riêng.
- (B) Chỉ so `tv1_pibt` vs `pibt2_pibt`, ghi rõ khác biệt swap.
- (C) Thêm `pibt2` với swap nếu binary hỗ trợ (kiểm tra CLI).

**Đề xuất:** **(A)** — bảng đối chiếu có 2 dòng: no-swap (cùng cấu hình) và swap-on (cải tiến).
**Owner:** `tv1` + `tv2`.
**Mốc:** trước P2.

---

### 3.3. Nhóm C — Lifelong MAPD (bonus)

#### D17 — Hợp đồng lifelong: input/output, starts, task stream, metric

**Trạng thái:** 🔴 (câu hỏi mở #4)
**Hiện trạng:**
- `run_lifelong_json_command` định nghĩa input **không có** `starts`; solver tự chọn và báo `starts`.
- Output kỳ vọng: `solved`, `runtime_ms`, `starts`, `tasks_finished`, `throughput`, `service_time`, `trajectory`.
- `run_lifelong_json_command` **tin** `throughput`/`service_time` nếu solver báo; fallback `tasks_finished/(len(traj)-1)`.
- External `run_pibt2_mapd` tính:
  - `service_time = mean(finished - appear)` từ log task;
  - `throughput = tasks_finished / (makespan or max_timestep)`;
  - `solved = (solved==1) or (makespan>=max_timestep and tasks_finished>0)`.
- TV3 chưa có code; `PLAN_TV3.md` nói starts từ 50 ô `e`, task `s→s`, `task_frequency=1.0`, `task_num=500`, T=500.

**Vì sao cần chốt:** nếu TV3 và external tính throughput/service time khác mẫu số, bảng so sánh sai; nếu `solved` khác nghĩa, SR bonus sai.

**Phương án cần chốt:**
1. **Starts:** chỉ lấy từ 50 ô `e`, phân biệt; N≤50; báo `starts` trong output.
2. **Task stream:** mỗi bước release 1 task khi chưa đủ `task_num`; pickup/delivery thuộc 302 ô `s`; `p≠d`; task có `release`/`finish`.
3. **`solved`:** (A) episode chạy hết T bước không va chạm (bất kể số task); (B) tất cả `task_num` task hoàn thành; (C) theo external: `solved==1` hoặc `makespan>=T && tasks_finished>0`.
4. **Throughput:** (A) `tasks_finished / T` với `T = len(traj)-1`; (B) `/ makespan`; (C) theo external.
5. **Service time:** trung bình `finish - release` trên task hoàn thành; cần `task_log` để `run_all` tính lại.
6. **Independent validation:** `run_all` nên recompute từ `task_log`, không tin số solver.

**Đề xuất:** chốt **A/A** (solved = hết T collision-free; throughput = tasks/T; T=len(traj)-1), yêu cầu output thêm `tasks`/`task_log`; `run_all` recompute; external cũng quy về cùng mẫu số. Nếu external không đổi được, ghi rõ khác biệt.
**Owner:** `tv3` + `tv2` (run_all).
**Mốc:** cuối P0 (để TV3 bắt đầu P1).

---

#### D18 — Số lượt/seed/timeout bonus

**Trạng thái:** 🟡
**Hiện trạng:**
- `config.yaml`: 5 N × 10 seed × 3 solver = 150 lượt (50 own + 100 ext); `time_limit_sec=5`, `max_timestep=500`.
- `PLAN.md`: 50 own + 100 ext.
- External pibt2 MAPD rất nhanh (~4 ms trong archive); own chưa có.

**Vì sao cần chốt:** nếu own TV3 chạy >5 s/episode, bị cắt; nếu 5 s quá rộng so với external, không sao nhưng cần ghi.

**Phương án:** (A) giữ 5 s; (B) nâng 10 s cho công bằng; (C) timeout riêng theo solver.
**Đề xuất:** **(A)** nếu TV3 kịp; nếu không, **(B)** và ghi rõ. Không đổi số seed (10) vì bonus.
**Owner:** `tv3`.
**Mốc:** trước P3.

---

#### D19 — So sánh PIBT-MAPD vs TP có cùng task stream không?

**Trạng thái:** 🔴
**Hiện trạng:**
- `run_pibt2_mapd` truyền `seed`, `task_frequency`, `task_num`, `specify_pikup_deliv_locs=1`.
- External tự sinh starts/tasks từ seed; TV3 own cũng tự sinh từ seed.
- Hai generator khác nhau → **không cùng task stream**, dù cùng seed.

**Vì sao cần chốt:** nếu báo cáo so sánh trực tiếp từng task, sẽ sai; nếu so phân bố, cần nói rõ.

**Phương án:**
- (A) So **phân bố** throughput/service time trên 10 seed, dùng Mann–Whitney; ghi rõ không cùng task stream.
- (B) Trích task stream từ external rồi nạp cho own (khó, cần log).
- (C) Tự sinh task stream chuẩn trong `run_all` rồi truyền cho cả hai (cần sửa external contract).

**Đề xuất:** **(A)** — trung thực và đủ cho bonus; nếu muốn paired comparison, làm (B) ở appendix.
**Owner:** `tv3`.
**Mốc:** trước P3.

---

#### D20 — Deadlock/`solved` của TP và own trên warehouse

**Trạng thái:** 🔴
**Hiện trạng:**
- `run_pibt2_mapd` coi `solved=1` nếu `solved==1` hoặc `makespan>=T && tasks_finished>0`; TP có thể deadlock.
- TV3 plan nói “50 lượt không deadlock”; nhưng TP có thể deadlock khi tải cao.

**Vì sao cần chốt:** nếu TP deadlock, `solved=0` và bị loại khỏi median; nếu own cũng deadlock, cần báo. Không được che giấu.

**Phương án:** (A) episode vẫn chạy T bước, `solved=1` nếu collision-free, throughput thấp phản ánh deadlock; (B) `solved=0` nếu deadlock; (C) báo cả hai.
**Đề xuất:** **(A) + ghi chú** — bonus đo throughput/service time, không phải SR one-shot.
**Owner:** `tv3`.
**Mốc:** trước P3.

---

### 3.4. Nhóm D — Báo cáo, thống kê, tuyên bố

#### D21 — Nguồn số & phân công hình/bảng

**Trạng thái:** 🔴
**Hiện trạng:** `docs/report_outline.md` đã có dàn ý 6 chương; hình/bảng dự kiến lấy từ `analyze_and_plot.py`; nhưng dữ liệu TV1 hiện có hai nguồn.

**Cần chốt:** bảng nào lấy từ `summary.csv` chính thức, bảng nào từ `tv1_eval`/`compare/`; ai vẽ hình nào; hình nào là “minh hoạ” vs “kết quả”.
**Đề xuất:** mọi hình/bảng chính từ `run_all.py` + `analyze_and_plot.py`; `tv1_eval`/`compare` chỉ appendix; cập nhật `report_outline.md` sau khi chốt D01/D11–D13.
**Owner:** `tv3` + `tv2`.
**Mốc:** trước P3.

---

#### D22 — Quy tắc thống kê thống nhất

**Trạng thái:** 🔴
**Hiện trạng:**
- `compare_with_reference.py` tính gap theo **median suboptimality**.
- `analyze_and_plot.py` tính gap theo **mean SoC** so với median reference.
- `log–log` dùng `effective_runtime`: LaCAM\* lấy `initial_runtime_ms`, TV1 lấy `runtime_ms` (loop), pibt2 lấy runtime gồm BFS.
- Median runtime chỉ trên lượt solved; Mann–Whitney chỉ trên solved.

**Cần chốt:**
1. Gap dùng **SoC** (không dùng suboptimality) và lấy median hai bên hay mean?
2. Log–log dùng `runtime_ms` (loop) hay `total_ms` (init+loop)? Nếu dùng loop, external pibt2 vẫn gồm BFS → vẫn lệch; cần ghi rõ hoặc dùng `total_ms` cho mọi solver.
3. Với LaCAM\*, dùng `initial_runtime_ms` cho tốc độ và SoC cuối cho chất lượng — đã đúng METRICS.
4. Báo `n` solved/unsolved mỗi nhóm.

**Đề xuất:** gap theo **median SoC** (nhất quán `METRICS.md` §2.4); log–log dùng **`total_ms`** cho own + `runtime_ms` external, ghi rõ; hoặc dùng `runtime_ms` và ghi rõ external gồm BFS. Chọn một, không trộn.
**Owner:** `tv3`.
**Mốc:** trước P3.

---

#### D23 — Tuyên bố lý thuyết & trích dẫn

**Trạng thái:** 🔴
**Hiện trạng:**
- `PLAN_TV1.md` §2 ghi “Algorithm 4 (Swap Trick)” cho paper 2022 — **sai**; paper 2022 không có Algorithm 4.
- `README.md`/`BENCHMARK.md` có chỗ nói “PIBT không complete” nhưng chưa nêu điều kiện reachability.
- `METRICS.md` đúng hướng.

**Cần chốt:**
- PIBT: chỉ khẳng định **reachability** dưới điều kiện mọi cặp kề thuộc chu trình đơn; **không complete** one-shot; không tối ưu.
- Swap: dẫn paper 2023; detector là heuristic, **không complete**.
- LaCAM: complete theo paper 2023; LaCAM\* eventual optimal.
- EECBS: bounded suboptimal \(w=1.2/1.0\); gap chỉ so cùng ngưỡng.
- Không trích code external làm nguồn lý thuyết.

**Đề xuất:** sửa `PLAN_TV1.md`, `README`/`BENCHMARK` nếu cần; thống nhất wording trong báo cáo.
**Owner:** `tv1` + `tv2`.
**Mốc:** trước P4.

---

### 3.5. Nhóm E — Git, quy trình, tái lập

#### D24 — Git identity & commit riêng từng thành viên

**Trạng thái:** 🔴
**Hiện trạng:** 3 commit đều `newfrogg <giahinhnguyenle@gmail.com>`; yêu cầu đề mục 6 là mỗi thành viên commit bằng tài khoản riêng.
**Phương án:**
- (A) Mỗi người `git config user.name/email` đúng; commit phần mình; không rewrite history cũ, chỉ đảm bảo từ giờ.
- (B) Rewrite/author lại commit cũ (rủi ro).
- (C) Dùng `git commit --author` cho từng commit.

**Đề xuất:** **(A)**; TV1 commit phần đang untracked; TV2/TV3 commit khi có mã; kiểm tra `git log --format='%an <%ae>'`.
**Owner:** cả nhóm.
**Mốc:** P0 (ngay).

---

#### D25 — Quyền sở hữu interface & thay đổi header

**Trạng thái:** 🔴
**Hiện trạng:** `src/tv1/*.h` là interface dùng chung; TV2/TV3 sẽ include; TV1 có thể đổi `Config`/`pibt_step`.
**Cần chốt:**
- Ai được sửa header? Đề xuất: TV1 sở hữu `map_loader.h`, `dist_table.h`, `pibt.h`, `swap_trick.h`; TV2/TV3 chỉ include, muốn đổi phải báo và có test.
- Freeze interface sau P0; thay đổi phải có version/commit message.
- `pibt_step_constrained`/`StepStats` là phần mở rộng chính thức, không phải tạm.

**Đề xuất:** ghi vào `PLAN_TV1.md §4` và `PLAN_TV2/3 §4`.
**Owner:** `tv1`.
**Mốc:** cuối P0.

---

#### D26 — Trạng thái TV2/TV3 và deadline gỡ block

**Trạng thái:** 🔴
**Hiện trạng:** TV2/TV3 chưa có mã; TV1 đã có API nhưng chưa được dùng thật.
**Cần chốt:**
- TV2 nhận `pibt.h`, `pibt_step_constrained`, fixture deadlock/livelock; deadline P1.
- TV3 nhận `DistTableCache`, priority bias (D10), lifelong contract (D17); deadline P1.
- Ai chạy E1/E2/E3 chính thức? `tv2` chủ trì theo PLAN; `tv3` thống kê.

**Đề xuất:** chốt deadline theo P0/P1/P2 trong cuộc họp; ghi vào `PLAN.md`.
**Owner:** `tv2` + `tv3`.
**Mốc:** họp tuần này.

---

#### D27 — Build/tái lập external & môi trường

**Trạng thái:** 🟡
**Hiện trạng:** submodule có; binary build bị ignore; README có lệnh build; TV1 eval `assert` external tồn tại (có thể crash nếu thiếu); `run_all` skip nếu thiếu.
**Cần chốt:**
- Mọi thành viên build được `external/*` bằng lệnh README (`CMAKE_POLICY_VERSION_MINIMUM=3.5`, `-include cstring -include cstdint`, `-j2`).
- Không commit binary; ghi version/commit submodule.
- `tv1_eval` không nên `assert`; dùng skip/WARN như `run_all` nếu là script chính thức.

**Đề xuất:** kiểm tra build trên máy từng người; sửa `tv1_eval` nếu cần.
**Owner:** cả nhóm.
**Mốc:** trước E1.

---

#### D28 — Đóng các câu hỏi mở #1–#7 của `PLAN.md`

**Trạng thái:** 🔴
**Bảng đóng:**

| # | Câu hỏi | Xử lý ở | Đề xuất |
|---|---|---|---|
| 1 | E3 giữ N=40 room? | D13 | Giữ (1,28 s < 10 s) |
| 2 | Thêm LaCAM\* E3? | D13 | Có (+180 lượt) |
| 3 | E3 makespan hay chỉ SoC? | D13 | SoC chính, makespan appendix |
| 4 | Phương án lifelong TV3? | D17–D20 | PIBT-MAPD step-by-step + contract mới |
| 5 | Mở rộng empty-8-8/maze? | D29 | Không bắt buộc; chỉ appendix nếu còn thời gian |
| 6 | Timeline chi tiết | D24/D26 | Chốt trong họp |
| 7 | Số lượt & thời gian thật | D01/D11–D13/D18 | Cập nhật sau mỗi đợt chạy |

**Owner:** cả nhóm.
**Mốc:** họp tuần này.

---

### 3.6. Các điểm phụ nhưng không được bỏ sót

| # | Điểm | File/bằng chứng | Đề xuất |
|---|---|---|---|
| D29 | `empty-8-8`/maze mở rộng | `PLAN.md` câu hỏi #5; `empty-8-8.map` chỉ unit test | Không đưa vào E1–E3; chỉ appendix nếu còn thời gian |
| D30 | Fixture deadlock/livelock cho TV2 | `src/tv1/tests/livelock_instance.json`, `deadlock_instance.json` | TV2 dùng đúng path; thêm test completeness; TV1 không đổi path |
| D31 | `pibt2_pibt` vs `tv1_pibt_swap_off` | `config.yaml`; `compare/` | Dùng no-swap làm so chính; swap-on là cải tiến (D16) |
| D32 | `profile_ms` giả của TV1 | `main.cpp`: `{init_ms, runtime_ms, 0, 0}` | Không dùng để so profiling với TV2; sửa theo D07 |
| D33 | `search_iterations` của TV1 = timestep | `main.cpp` | Đổi tên `solver_steps` hoặc ghi rõ; D07 |
| D34 | `validated` của `tv1_eval` | `run_tv1_eval.py` | Sửa theo D06 |
| D35 | `run_lifelong_json_command` tin throughput/service_time | `run_all.py` | Recompute từ task log; D17 |
| D36 | External MAPD `solved` logic | `run_pibt2_mapd` | Ghi rõ khác one-shot; D17/D20 |
| D37 | `compare_with_reference` dùng suboptimality median cho gap | `compare_with_reference.py` | Thống nhất với `analyze`; D22 |
| D38 | `analyze_and_plot` dùng mean gap, median ref | `analyze_and_plot.py` | Chọn median/mean rõ; D22 |
| D39 | `log–log` dùng runtime khác nguồn | `analyze_and_plot.py` | Dùng `total_ms` hoặc ghi rõ; D22 |
| D40 | `tv1_eval` không nằm trong `summary.csv` | `results/tv1_eval/` | D01 |
| D41 | `config.yaml` đang modified, chưa commit | `git diff` | Commit dưới tài khoản TV1 sau khi chốt D11/D16 |
| D42 | `.gitignore` chặn `*.png`/raw | `.gitignore` | Giữ; commit figure dạng PDF/PNG riêng nếu cần; ghi rõ |
| D43 | `warehouse.map.pd` chỉ TV3 đọc | `PLAN_TV3 §4` | TV1 `Map` không cần `s/e`; TV3 tự parse `.pd`; không sửa `Map` trừ khi cần |
| D44 | `time_limit_sec` bonus 5 s | `config.yaml` | D18 |
| D45 | `pibt_step` không có priority bias cho MAPD | `pibt.h` | D10 |
| D46 | `DistTableCache` memory khi 302 goal | `dist_table.h` | D09 |
| D47 | `make_initial_config` default true | `pibt.h` | D02 |
| D48 | binary `--swap` default true vs library false | `main.cpp`/`pibt.h` | Ghi rõ; D04/Q15 |
| D49 | `--dist-init` không có trong config | `config.yaml` | Thêm nếu chốt dùng; D02 |
| D50 | Báo cáo `runtime_ms` pibt2 bị 0 ms | `compare/` | Dùng `wall_ms`/float; ghi rõ external integer ms |

---

## 4. Ma trận phủ yêu cầu (kiểm tra không bỏ sót)

| Yêu cầu / tài liệu | Nội dung | Mục xử lý | Trạng thái |
|---|---|---|---|
| Đề 3.2.1 | Định nghĩa hình thức, luật va chạm | §1 P1–P7, D23 | 🟢 |
| Đề 3.2.2 | Reachability, không complete, completeness LaCAM, eventual optimality | D23, D02, D04 | 🔴 cần wording |
| Đề 3.2.3 | Độ phức tạp | D07, D23 | 🟡 |
| Đề 3.2.4 | Log–log, profiling, số node mọi lượt | D07, D22 | 🔴 |
| Đề 3.2.5 | Ablation swap, độ nhạy \(t\) | D12, D16 | 🔴 |
| Đề 3.2.6 | Optimality gap | D13, D22 | 🔴 |
| Đề 3.3 | Seed, tách tập, 30 lần, median/IQR, Mann–Whitney, phần cứng + peak RSS | D14, D15, D22 | 🔴 |
| Đề 4.3 | 100–1.000 agent, ≥2 map, EECBS | D11, D13 | 🔴 |
| Đề 5.3 | Tự cài + unit test | §0, D03, D25, D30 | 🟡 TV1 xong; TV2/3 chưa |
| Đề 6 | PDF + video + Git riêng | D24, D26 | 🔴 |
| Bonus | Lifelong throughput/service time | D17–D20 | 🔴 |
| `PLAN.md` P0 | Git identity, interface, timeline | D24–D28 | 🔴 |
| `PLAN.md` câu hỏi #1–#7 | Đóng câu hỏi | D28 | 🔴 |
| `README` §5.2 | JSON contract | §2.2, D05, D07 | 🔴 |
| `BENCHMARK` | E1–E4, số lượt | D01, D11–D13, D18 | 🔴 |
| `METRICS` | 12 metric, đồng hồ | D05–D07, D22 | 🔴 |
| `IMPLE_PIBT` Q1–Q15 | Đã chốt | §1.2 | 🟢 nhưng cần lan truyền |

---

## 5. Agenda họp đề xuất (60–90 phút)

| Thời lượng | Nội dung | Mục tiêu |
|---:|---|---|
| 5' | Snapshot & cảnh báo | Thống nhất hiện trạng, hai pipeline |
| 10' | Chốt D01 (nguồn số), D24 (Git) | Gỡ block lớn nhất |
| 15' | Chốt D02, D03, D04, D10 (thuật toán/interface) | TV2/TV3 có thể code |
| 10' | Chốt D05–D09 (metric/thời gian/cache) | TV3 pipeline & TV2 profiler |
| 10' | Chốt D11–D13 (E1–E3) | Chốt số lượt/baseline |
| 10' | Chốt D17–D20 (lifelong) | TV3 có contract |
| 5' | Chốt D21–D23 (báo cáo/thống kê) | Tránh trộn số |
| 5' | Chốt D25–D28 + deadline | Đóng câu hỏi mở |
| 5' | Ghi biên bản vào §7 | Không bỏ sót |

**Quy tắc họp:** mỗi mục chỉ chốt **một** phương án; nếu chưa đủ dữ liệu, ghi “pilot rồi chốt” + người + hạn; không để “ai cũng hiểu khác”.

---

## 6. Action items sau họp (điền người/hạn)

| # | Việc | Owner | Hạn | Output |
|---|---|---|---|---|
| A1 | Chốt pipeline chính thức, archive `tv1_eval` | tv2/tv3 | trước E1 | Quyết định trong §7 |
| A2 | Chốt `dist_init` mặc định + cập nhật config/test | tv1 | trước E2 | Commit + ghi chú |
| A3 | Chốt `pibt_step_constrained` + test chung | tv1/tv2 | cuối P0 | Test pass |
| A4 | Chốt metric field dictionary + sửa output | tv3/tv1/tv2 | trước P2 | Bảng field |
| A5 | Chốt lifelong contract + sửa `run_lifelong_json_command` | tv3/tv2 | cuối P0 | README §5.3 |
| A6 | Chốt E3 (N=40, LaCAM\*, makespan) | tv2/tv3 | sau pilot | Config cập nhật |
| A7 | Cấu hình Git từng người + commit phần đang có | cả nhóm | P0 | `git log` đúng |
| A8 | Cập nhật `PLAN_TV1` citation, `README` contract, `BENCHMARK` trạng thái | tv1/tv3 | P1 | Doc diff |
| A9 | Build external trên máy từng người | cả nhóm | trước E1 | Log build |
| A10 | Cập nhật `docs/report_outline.md` theo quyết định | tv3 | P3 | Outline mới |

---

## 7. Biên bản chốt (điền trong họp)

| Mục | Phương án chốt | Người chốt | Ngày | Ghi chú |
|---|---|---|---|---|
| D01 |  |  |  |  |
| D02 |  |  |  |  |
| D03 |  |  |  |  |
| D04 |  |  |  |  |
| D05 |  |  |  |  |
| D06 |  |  |  |  |
| D07 |  |  |  |  |
| D08 |  |  |  |  |
| D09 | Dùng chung `DistTableCache` (lazy per-goal BFS) của `tv1` cho movement `tv3` (A1) | tv1/tv3 | 2026-11-29 | `merge.md` §1, §4.3 |
| D10 | Tách mechanism (`tv1::pibt_step_ordered`) / policy Algorithm 3 (adapter `tv3`) | tv1/tv3 | 2026-11-29 | `merge.md` §1, §4.1, §4.3 |
| D11 |  |  |  |  |
| D12 |  |  |  |  |
| D13 |  |  |  |  |
| D14 |  |  |  |  |
| D15 |  |  |  |  |
| D16 |  |  |  |  |
| D17 |  |  |  |  |
| D18 |  |  |  |  |
| D19 |  |  |  |  |
| D20 |  |  |  |  |
| D21 |  |  |  |  |
| D22 |  |  |  |  |
| D23 |  |  |  |  |
| D24 |  |  |  |  |
| D25 |  |  |  |  |
| D26 |  |  |  |  |
| D27 |  |  |  |  |
| D28 |  |  |  |  |

---

## 8. Phụ lục — Lỗi/tài liệu cần sửa ngay (không cần họp)

| # | File | Hiện trạng | Sửa thành |
|---|---|---|---|
| F1 | `src/tv1/PLAN_TV1.md` §2 | “Algorithm 4 (Swap Trick)” cho paper 2022 | PIBT 2022 Alg 1; swap 2023 §4.2 Alg 4 |
| F2 | `README.md` §5.2 | Contract chỉ liệt kê 5 field output | Thêm optional `init_ms`, `total_ms`, `lower_bound`, `profile_ms`, `search_iterations`, `ll_nodes`, `swap_*`, `backtracks`, `termination_reason` |
| F3 | `METRICS.md` §3 | Nói own code có `init_ms`/`runtime_ms` | Ghi rõ `run_all.py` hiện chỉ đọc `runtime_ms`; cần wire `init_ms` (D05/D07) |
| F4 | `BENCHMARK.md` §5 | “Chưa chạy cấu hình chính thức” | Cập nhật sau khi chốt D01; ghi `tv1_eval` là pilot |
| F5 | `PLAN.md` P0 | Git per-member chưa tick | Tick sau khi D24 hoàn tất |
| F6 | `docs/report_outline.md` | Hình/bảng dự kiến theo E1–E3 cũ | Cập nhật sau D11–D13 |
| F7 | `src/tv1/IMPLE_PIBT.md` Q15 | Library default false, binary default true | Ghi rõ “binary mặc định on; library mặc định off” |
| F8 | `src/tv1/IMPLE_PIBT.md` Q10 | `init_ms` optional, chưa wire | Ghi rõ “cần TV3 wire; hiện chưa dùng” |
| F9 | `benchmarks/results/tv1_eval` | Untracked, không nằm trong `.gitignore` | Quyết định commit script/report, ignore raw lớn (D41) |
| F10 | `benchmarks/config.yaml` | Modified, chưa commit | Commit sau khi chốt D11/D16 |

---

> **Nguyên tắc cuối:** nếu một điểm chưa có trong bảng §7 nghĩa là **chưa chốt**; không được coi “mặc định trong code” là quyết định của nhóm. Mọi thay đổi interface/metric phải kèm commit và cập nhật tài liệu tương ứng.
