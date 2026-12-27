# METRICS.md — Định nghĩa & Quy chuẩn Đo đạc (Đề 10)

> Tài liệu chuẩn hóa công thức, đồng hồ đo thời gian và kiểm định thống kê cho 12 chỉ số của Đề 10. Diễn giải trực quan qua ví dụ xem tại [README.md §1.3](README.md#13-ví-dụ-trực-quan-55-5-robot--hiểu-bài-toán-và-đọc-đúng-mọi-thước-đo); cấu hình chạy xem tại [BENCHMARK.md](BENCHMARK.md).

---

## 1. Danh mục 12 metric

| # | Metric | Phạm vi đo | Đề mục |
|---|---|---|---|
| 1 | **Success rate** (%) | % lượt giải xong trong **10 s** và `validated` (≥ 30 seed) | 4.3, 3.3 |
| 2 | **`validated`** | Giám khảo độc lập kiểm 5 luật hợp lệ | 5.3 |
| 3 | **Runtime** (ms) | Median ± IQR; tách init và tổng | 3.3 |
| 4 | **SoC, Makespan** | Tổng bước đội / bước robot cuối dừng hẳn | 4.3 |
| 5 | **SoC / LB** | Độ đội chi phí so với tổng đường ngắn nhất đơn lẻ | 4.3 |
| 6 | **Đường anytime** | Cải thiện chất lượng theo thời gian (LaCAM\* external) | 4.3 |
| 7 | **Log–log α, R²** | Hệ số mở rộng $T \propto N^\alpha$ | 3.2 |
| 8 | **Optimality gap** (%) | Chênh lệch % SoC so với EECBS ($w=1.2$ hoặc $w=1.0$) | 3.2 |
| 9 | **Mann–Whitney p** | Kiểm định phi tham số hai phía ($\alpha = 0{,}05$) | 3.3 |
| 10 | **Bộ nhớ đỉnh (MB)** + phần cứng | Peak RSS mỗi lượt và thông số máy chạy | 3.3 |
| 11 | **Profile + số node** | Chi phí BFS/PIBT/hash (1 instance) và số trạng thái mọi lượt | 3.2 |
| 12 | **Throughput, Service time** | Số đơn/bước và bước chờ trung bình mỗi đơn (Lifelong bonus) | Bonus +1 |

---

## 2. Công thức toán học

### 2.1. Success rate và `solved`
Tỷ lệ % lượt giải thành công (`solved = 1` khi tìm được nghiệm hợp lệ trước timeout 10 s):
$$\text{SR}(\%) = \frac{100}{K} \sum_{s=1}^{K} \text{solved}_s, \qquad K = 30$$

### 2.2. `validated` — kiểm tra quỹ đạo độc lập
Một quỹ đạo $p_i(t)$, $i = 1..N$, $t = 0..T$ chỉ hợp lệ khi thỏa mãn đồng thời 5 luật (hiện thực trong `validate_trajectory` của [run_all.py](benchmarks/run_all.py) và validator riêng của `tv2`):
1. **Trong bản đồ, tránh vật cản:** $p_i(t) \in V_{\text{free}}$.
2. **Bước đi hợp lệ:** $\|p_i(t) - p_i(t-1)\|_1 \le 1$.
3. **Không va chạm đỉnh:** $p_i(t) \ne p_j(t)$ với mọi $i \ne j$.
4. **Không va chạm cạnh:** không tồn tại $(i, j)$ sao cho $p_i(t-1) = p_j(t)$ và $p_i(t) = p_j(t-1)$.
5. **Tới đích** (One-Shot MAPF): $p_i(T) = g_i$.

### 2.3. SoC, Makespan, LB và Suboptimality
Với $c_i = \min\{t \mid \forall \tau \ge t:\ p_i(\tau) = g_i\}$ là thời điểm robot $i$ dừng hẳn tại đích:
$$\text{SoC} = \sum_{i=1}^{N} c_i, \qquad \text{Mk} = \max_i c_i, \qquad \text{LB} = \sum_{i=1}^{N} d^*(s_i, g_i), \qquad \text{Suboptimality} = \frac{\text{SoC}}{\text{LB}} \ge 1$$

### 2.4. Optimality gap
Độ chênh lệch % SoC của thuật toán $A$ so với chuẩn đối chiếu $B$ (E1/E2: EECBS $w=1.2$; E3: EECBS $w=1.0$):
$$\text{Gap}_B(\%) = \frac{\text{SoC}_A - \text{SoC}_B}{\text{SoC}_B} \times 100\%$$

### 2.5. Log–log α và R²
Hồi quy tuyến tính log–log đánh giá tốc độ tăng thời gian chạy theo $N$ (sàn `0,5 ms` tránh $\log 0$ với instance nhỏ):
$$\log_{10}\big(\max(T,\ 0{,}5\text{ ms})\big) = \alpha \cdot \log_{10} N + \beta \quad\Rightarrow\quad T \propto N^{\alpha}$$

### 2.6. Lifelong MAPD: Throughput và Service time (bonus)
Đo bằng **bước mô phỏng** (khác với ms CPU của runtime):
$$\text{Throughput} = \frac{|\mathcal{T}_{\text{done}}|}{T}, \qquad \bar{\tau} = \frac{1}{|\mathcal{T}_{\text{done}}|}\sum_{k \in \mathcal{T}_{\text{done}}} \big(t_{\text{finish},k} - t_{\text{release},k}\big)$$

---

## 3. Đồng hồ đo thời gian

| Nguồn | Biến | Đồng hồ | Gồm tiền xử lý? | Lưu ý |
|---|---|---|---|---|
| `external/pibt2` | `runtime_ms` | `std::chrono` **nguyên ms** | Có (BFS) | Bài `< 1 ms` bị làm tròn về **0 ms** |
| `external/lacam3` | `initial_runtime_ms`, `runtime_ms` | `Deadline` **nguyên ms** | Có | Anytime `runtime_ms` luôn ≈ ngân sách (10 s) |
| `external/EECBS` | `runtime_ms` | `clock()` CPU time | Không (tách riêng) | Đơn luồng → CPU ≈ wall time |
| Code tự cài (`tv1`–`tv3`) | `init_ms`, `runtime_ms` | `steady_clock` **số thực ms** | Tách rõ 2 trường | Tránh lỗi làm tròn `0 ms` |
| Python wrapper | `wall_ms` | `time.perf_counter()` | Có (I/O + spawn) | Tổng thời gian end-to-end |

**Quy tắc:** Với LaCAM\*, so **`initial_runtime_ms`** về tốc độ ra nghiệm đầu và so chất lượng theo mốc thời gian cho đường anytime; **không** dùng `runtime_ms` tổng (~10 s) để so tốc độ.

---

## 4. Đường anytime và bẫy SoC vs SoL

**SoL** (*Sum of Loss*) miễn tính các nhịp robot đứng yên đúng trên đích ngay cả khi sau đó phải bước ra nhường đường:
$$\text{SoL} = \sum_{i=1}^{N}\sum_{t=1}^{T} \mathbb{I}\big[p_i(t-1) \ne g_i \lor p_i(t) \ne g_i\big] \le \text{SoC}$$
- `external/lacam3` ghi đường anytime theo **SoL** ([planner.cpp](external/lacam3/lacam3/src/planner.cpp)) nhưng dòng chốt `soc=` cuối file tính theo **SoC** ([metrics.cpp](external/lacam3/lacam3/src/metrics.cpp)) — ví dụ `random-32-32-20`, $N=100$: SoL `2.534 → 2.502`, SoC cuối `2.632`.
- **Quy tắc:** Chỉ so SoL với SoL, SoC với SoC; tuyệt đối không so chéo hai thang này.

---

## 5. Quy chuẩn thống kê

- Báo cáo **Median ± IQR** ($Q_{25\%}..Q_{75\%}$) để tránh nhiễu bởi ngoại lai.
- Mọi kết luận so sánh *"A tốt hơn B"* dùng **Mann–Whitney U hai phía**, $\alpha = 0{,}05$ (`scipy.stats.mannwhitneyu`): $p < 0{,}05$ mới có ý nghĩa thống kê.
- Ngẫu nhiên chạy **≥ 30 seed/instance**; tất định (EECBS) chạy 1 lượt.
- Lượt timeout (10 s) tính fail vào `SR`, **không** đưa vào `median runtime`.

---

## 6. Bộ đếm trạng thái (số node)

Đo độ phức tạp độc lập phần cứng (bổ trợ cho so sánh runtime C++17):
- **EECBS:** `hl_nodes` (CBS tree), `ll_nodes` (low-level A\*).
- **LaCAM (tự cài):** số `HNode` đã mở, số `LNode` / lần sinh PIBT, số lần kiểm tra va chạm.
- **PIBT (tự cài):** số lần gọi đệ quy `pibt(...)` mỗi bước thời gian.

---

## 7. Checklist tránh bẫy trước khi kết luận

- [ ] Không so chéo `SoL` với `SoC` (§4).
- [ ] Không dùng `runtime_ms` tổng của LaCAM\* (~10 s) để so tốc độ (§3).
- [ ] Không dùng `mean` thay `median ± IQR`, không bỏ qua `Mann–Whitney p < 0,05` (§5).
- [ ] Không đưa lượt timeout vào `median runtime` (vẫn tính vào `SR`).
- [ ] Mọi lượt thành công đều phải `validated = True` (§2.2).
- [ ] Chỉnh tham số trên `random-2`, lấy số báo cáo trên `random-1`.
- [ ] Ghi kèm `seed`, thông số phần cứng và `peak_mem_mb`.