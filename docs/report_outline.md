# docs/report_outline.md — Dàn ý Báo cáo BTL Đề 10

> **Bố cục theo chuẩn báo cáo nghiên cứu KHMT** — mạch logic *Mở đầu → Phát biểu bài toán → Công trình liên quan → Hiện thực hóa → Thực nghiệm & Đánh giá → Kết luận* (cùng cấu trúc với paper gốc LaCAM, AAAI 2023 và Stern et al., SoCS 2019; khớp mẫu báo cáo đồ án CNTT: Tổng quan → Cơ sở lý thuyết → Cài đặt → Thử nghiệm → Kết luận).
> **Cách dùng:** mỗi thành viên viết các **mục con** được gán trong dàn ý (`tv1` — Nguyễn Lê Gia Hinh · `tv2` — Đinh Vũ Minh Nhật · `tv3` — Nguyễn Duy Hòa) → ghép PDF chung → quay video theo §4. Hoàn thành mục nào thì tick ☑.
> **Tài liệu nền:** [PLAN.md](../PLAN.md) · [README.md](../README.md) · [BENCHMARK.md](../BENCHMARK.md) · [METRICS.md](../METRICS.md).

---

## 1. Bảng ánh xạ yêu cầu đề bài → chương/mục báo cáo (đối chiếu khi chấm)

| Yêu cầu của đề | Chương / mục | Người viết | Nguồn dữ liệu / bằng chứng |
|---|---|---|---|
| **Mục 3.2.1** — Định nghĩa hình thức MAPF, luật va chạm | §2.1–2.3 | `tv1` | README §1.2, Stern et al. 2019 (5 luật) |
| **Mục 3.2.2** — Tính đúng; reachability & tính *không* complete của PIBT | §3.2, §4.7 | `tv1` | Chứng minh từ paper AIJ 2022 + ví dụ deadlock (unit test Deadlock) + đồ thị SR suy giảm theo N (§5.4) |
| **Mục 3.2.2** — Completeness của LaCAM; eventual optimality của LaCAM\* | §3.3, §5.7 | `tv2` | Chứng minh paper AAAI 2023 + thực nghiệm giải instance deadlock của `tv1` + đường anytime (E1/E2) |
| **Mục 3.2.3** — Phân tích độ phức tạp | §3.2–3.4, §5.9 | `tv1`/`tv2`/`tv3` | Phân tích lý thuyết $O(N \log N)$/bước + bảng profiler 1 instance |
| **Mục 3.2.4** — Log–log $\alpha, R^2$; profiling 1 instance; **số node mọi lượt** | §5.4, §5.9 | `tv2` | `analyze_and_plot.py` (E1) + profiler `src/tv2` + `num_nodes` trong `summary.csv` |
| **Mục 3.2.5** — Ablation (Swap trick) + độ nhạy tham số (thời gian $t$) | §5.5 | `tv1` (swap) + `tv2` ($t$) | `exp2_ablation` + `exp2_sensitivity` (360 lượt, Mann–Whitney $p$) |
| **Mục 3.2.6** — Optimality gap trên instance nhỏ | §5.6 | `tv2` (+`tv3` bảng) | `exp3_gap` vs EECBS $w=1.0$ (SoC/LB) |
| **Mục 3.3** — Seed cố định, tách random-2/random-1, ≥ 30 lần, median ± IQR, Mann–Whitney $p$, phần cứng + **bộ nhớ đỉnh** | §5.1–5.3 | `tv3` | `stats_eval.py`, `peak_mem_mb` mọi lượt, bảng CPU/RAM/OS |
| **Mục 4.3** — Quy mô lớn 100–1.000 robot, ≥ 2 bản đồ, vs EECBS | §5.4 | `tv2` | `exp1_scalability` (1.092 lượt) |
| **Mục 5.3** — Tự cài lõi + unit test (không dùng mã gốc) | Chương 4 | cả nhóm | `src/tv*/` + 4 unit test/TV + `compare_with_reference.py` PASS/WARN + quy tắc nguồn PLAN.md §1 |
| **Mục 6** — PDF + video 20–25 phút + Git commit riêng từng thành viên | Toàn báo cáo + §4 (video) | cả nhóm | `git log --stat` theo tác giả; Phụ lục E |
| **Bonus (+1)** — Lifelong MAPD: throughput & service time | §2.4, §3.4, §5.8 | `tv3` | `exp4_lifelong_mapd` (50 own + 100 ext trên `warehouse.map`) |

> ⚠️ **Kiểm tra chéo trước khi nộp:** mỗi dòng bảng trên phải tìm thấy **chương số + trang** trong PDF; thiếu mục nào thì bổ sung trước khi render bản cuối.

---

## 2. Dàn ý chi tiết báo cáo PDF (6 chương + tài liệu tham khảo + phụ lục, ~30–40 trang)

### Phần đầu (trang bìa → danh mục)
Trang bìa, lời cam đoan, mục lục tự động, danh mục hình/bảng, danh mục từ viết tắt (MAPF, SoC, SR, LB, PIBT, LaCAM, EECBS, TP, MAPD, IQR...).

### Chương 1 — Mở đầu *(viết: `tv1` tổng hợp)* — ~2 trang
- 1.1. Bối cảnh & lý do chọn đề tài: từ 1 robot → 1.000 robot trên sàn kho; MAPF là nền tảng điều phối đa robot.
- 1.2. Mục tiêu & phạm vi: tự cài 3 lõi (PIBT, LaCAM, Lifelong MAPD) từ paper; đối chiếu 3 bản gốc (`external/`); benchmark quy mô 100–1.000 robot vs EECBS; dùng LaCAM\* tham chiếu cho anytime, không nghiên cứu LNS/LNS2 độc lập.
- 1.3. Phương pháp nghiên cứu: lý thuyết (chứng minh từ paper) + hiện thực (C++17, unit test) + thực nghiệm (~1.800 lượt, thống kê median ± IQR, Mann–Whitney).
- 1.4. Đóng góp chính (3–5 gạch đầu dòng định lượng, điền số sau E1).
- 1.5. Bố cục báo cáo.

### Chương 2 — Phát biểu bài toán *(viết: `tv1`, `tv3` viết §2.4)* — ~3 trang
- 2.1. **Định nghĩa hình thức MAPF** (Stern et al. 2019): đồ thị $G=(V,E)$ trên lưới, $N$ agent, cặp (start, goal) phân biệt. *(Đề 3.2.1)*
- 2.2. **5 luật va chạm** (đỉnh, cạnh, vật cản) + ngữ nghĩa thời gian rời rạc; nghiệm hợp lệ.
- 2.3. **Hàm mục tiêu**: SoC, Makespan, cận dưới LB (tổng đường ngắn nhất đơn lẻ); ví dụ walkthrough 5×5 (README §1.3). Độ khó: NP-hard khi tối ưu.
- 2.4. **Biến thể Lifelong (MAPD)** *(tv3)*: nhận đơn lấy–trả liên tục, `.pd` (`s`/`e`), điều kiện *well-formed*; metric riêng throughput & service time.
- 2.5. Chuẩn benchmark MovingAI (`.map`/`.scen`) — bộ bản đồ nhóm dùng.

### Chương 3 — Công trình liên quan *(mỗi mục một người viết, `tv1` đồng loại chữ)* — ~6–7 trang
> Trình bày theo dòng chảy lịch sử: từ tìm kiếm tối ưu → phản xạ tức thời → tìm kiếm cấu hình → lifelong; mỗi công trình nêu **cơ chế + tính chất lý thuyết đã chứng minh + điểm mạnh/yếu** — đây chính là chỗ trả lời mục 3.2.2 (completeness/reachability) và 3.2.3 (độ phức tạp).

- 3.1. Dòng tìm kiếm có bảo đảm: Prioritized planning → CBS → ECBS → **EECBS** (Li et al. AAAI 2021, bounded-suboptimal $w$; dùng làm chuẩn đối chiếu). *(viết: `tv2`)*
- 3.2. **PIBT** *(viết: `tv1`)* — kế thừa ưu tiên, đệ quy `pibt(u,i)` (Algorithm 1), Swap Trick (Algorithm 4), Backward BFS; **reachability** (chứng minh tóm tắt + kiểm chứng 100 lượt); **tính không complete** (ví dụ deadlock hình vẽ); độ phức tạp trung bình $O(N \log N)$/bước, worst-case đệ quy.
- 3.3. **LaCAM & LaCAM\*** *(viết: `tv2`)* — không gian cấu hình (HNode/LNode), DFS + quay lui đặt ràng buộc, dùng PIBT sinh cấu hình kế, Zobrist hashing; **completeness** (chứng minh tóm tắt + thực nghiệm giải instance deadlock của `tv1`); **eventual optimality** của LaCAM\* (rewiring kiểu Dijkstra — lý thuyết, dữ liệu lấy từ external); độ phức tạp $O(N \log N)$/iteration + bộ nhớ theo HNode.
- 3.4. **Lifelong MAPD** *(viết: `tv3`)* — Token Passing (Ma et al. AAMAS 2017, deadlock khi tải cao) vs PIBT-MAPD (gán 1 bước); điều kiện well-formed ($N \le 50$ trên warehouse).
- 3.5. Bảng định vị: tóm tắt 4 hướng (EECBS / PIBT / LaCAM(-\*) / MAPD) × tiêu chí (tối ưu, complete, tốc độ, quy mô) → vì sao nhóm chọn tự cài PIBT + LaCAM + MAPD và dùng EECBS, LaCAM\* external làm chuẩn.

### Chương 4 — Hiện thực hóa *(mục 5.3 — mỗi TV viết mục lõi của mình, `tv1` viết khung chung)* — ~6 trang
- 4.1. **Quy tắc nguồn kiến thức**: lõi chỉ cài từ paper + pseudocode; ⛔ không đọc `external/*/src/` — nêu rõ để minh chứng tính tự cài. *(Đề 5.3)*
- 4.2. Kiến trúc repo: `src/tv1|tv2|tv3` (C++17), thư viện dùng chung (`map_loader`, `dist_table`, `pibt_step` — interface `tv1` giao cuối P0); `benchmarks/` pipeline; `external/` submodules chỉ để đối chiếu.
- 4.3. Lõi **PIBT** *(tv1)*: `pibt`, `swap_trick` (cờ `--swap on/off` phục vụ ablation §5.5), vòng lặp JSON I/O, `steady_clock` ms thực.
- 4.4. Lõi **LaCAM** *(tv2)*: `zobrist_hash`, `hnode`, `lnode`, `lacam` (DFS stack), `validator` (khớp 100% validator Python), `profiler`.
- 4.5. Lõi **Lifelong MAPD** *(tv3)*: `task_generator` (seed cố định, `task_frequency=1.0`), `assignment` (gán 1 bước), `lifelong_loop` (500 bước, dùng core PIBT `tv1`).
- 4.6. **JSON contract** (input/output solver) + validator độc lập 5 luật, tính lại SoC/makespan từ quỹ đạo, đo `peak_mem_mb` (`/usr/bin/time`).
- 4.7. **Unit test** (bảng tổng hợp đủ 4 test/TV — chi tiết ở Phụ lục A): DistTable/BFS thuận, seed tái lập, validity 100 lượt, deadlock *(tv1)*; Zobrist, validator, completeness chéo *(tv2)*; task generator, assignment, collision-free 500 bước *(tv3)*.
- 4.8. **Đối chiếu bản gốc**: bảng `own vs external` (SR, gap, p-value) từ `compare_with_reference.py` — PASS/WARN cùng xu hướng.

### Chương 5 — Thực nghiệm và đánh giá *(mục 3.3 — `tv3` viết §5.1–5.3, `tv2` chủ trì §5.4–5.7 + 5.9, `tv3` viết §5.8, `tv1` viết mục swap trong §5.5)* — ~10 trang
- 5.1. **Thiết kế thí nghiệm**: bộ bản đồ & vai trò (bảng BENCHMARK §2); seed 1–30 (thuật toán), EECBS 1 seed; **tách tập** `random-2` (chỉnh tham số) / `random-1` (báo cáo); timeout 10 s — lượt timeout tính fail vào SR nhưng **loại khỏi median runtime**; ma trận lượt E1–E4 (cập nhật số thật — câu hỏi mở 7).
- 5.2. **Môi trường**: bảng phần cứng (CPU/RAM/OS), chạy tuần tự, build `-j2` (RAM 8 GB).
- 5.3. **Metric & thống kê**: SR + `validated` (5 luật), runtime median ± IQR (tách init), SoC/Makespan/SoC–LB, gap (%), Mann–Whitney U hai phía $\alpha=0.05$ — chỉ kết luận "A > B" khi $p<0.05$; **Peak RSS (MB)** mọi lượt.
- 5.4. **E1 — Quy mô lớn** (empty-48-48, random-64-64-20; $N=100..1000$) *(tv2)*: SR, runtime median ± IQR, SoC/LB vs EECBS $w=1.2$; **log–log $\alpha, R^2$** bậc mở rộng; PIBT sụp ở mật độ cao, LaCAM giữ 100%. *(Đề 3.2.4, 4.3)*
- 5.5. **E2 — Ablation & độ nhạy** (random-32-32-20): Swap trick on/off (SR/SoC + $p$) *(tv1)*; LaCAM\* 1 s vs 10 s *(tv2)*. *(Đề 3.2.5)*
- 5.6. **E3 — Optimality gap** (random-32-32-10, room-64-64-8; $N=10/20/40$) *(tv2, tv3 bảng)*: bảng SoC/LB vs EECBS $w=1.0$ (chỉ SoC hay thêm makespan — câu hỏi mở 3). *(Đề 3.2.6)*
- 5.7. **Đường anytime LaCAM\*** *(tv2)*: SoL cải thiện theo thời gian (E1/E2) — dùng `initial_runtime_ms`, không so chéo SoL/SoC (bẫy METRICS §4).
- 5.8. **Bonus Lifelong MAPD** *(tv3)*: throughput & service time, own PIBT-MAPD vs external (PIBT-MAPD & TP) + $p$.
- 5.9. **Profiling & số node** *(tv2)*: bảng phân rã thời gian 1 instance (BFS/PIBT/hash/cấp phát) + số HNode/LNode mọi lượt + peak RSS. *(Đề 3.2.4)*
- 5.10. Thảo luận tổng hợp: trả lời câu hỏi nghiên cứu mở đầu chương 1; mọi kết luận kèm $p$-value.

### Chương 6 — Kết luận và hướng phát triển *(viết: `tv1` tổng hợp)* — ~1–2 trang
- 6.1. Kết quả chính (3–5 gạch đầu dòng định lượng, khớp §1.4).
- 6.2. Hạn chế: không tự cài LaCAM\* (anytime lấy external), không có nghiên cứu LNS/LNS2 độc lập; EECBS 1 seed, timeout 10 s, RAM 8 GB chạy tuần tự.
- 6.3. Hướng phát triển: tự cài LaCAM\*, mở rộng maze/`empty-8-8` (câu hỏi mở 5), biến thể continuous time.

### Tài liệu tham khảo (IEEE style)
Okumura et al. AIJ 2022 (PIBT) · Okumura AAAI 2023 (LaCAM) · Okumura AAMAS 2024 (LaCAM\*) · Li et al. AAAI 2021 (EECBS) · Ma et al. AAMAS 2017 (TP/MAPD) · Stern et al. SoCS 2019 · Zobrist 1970 — theo đúng phân công `PLAN_TV*.md` §2; không trích code gốc làm nguồn lý thuyết.

### Phụ lục
- **A.** Chi tiết unit test + input/output từng test case.
- **B.** Lệnh tái lập toàn bộ kết quả (`run_all.py`, `analyze_and_plot.py`, `config.yaml` — BENCHMARK §6).
- **C.** Bảng số liệu đầy đủ (SR/runtime/SoC/makespan/peak_mem theo map × $N$ × seed).
- **D.** Kết quả đối chiếu own vs external (file `benchmarks/results/compare/`).
- **E.** Phân công thành viên & thống kê Git commit theo tài khoản từng người *(đề mục 6)*.

---

## 3. Danh mục hình / bảng dự kiến (sinh từ `analyze_and_plot.py`, tránh vẽ tay)

| Hình/Bảng | Nội dung | Mục |
|---|---|---|
| Hình 1 | Ví dụ 5×5 walkthrough bài toán (README §1.3) | 2.3 |
| Hình 2 | Sơ đồ dòng chảy thuật toán MAPF (từ CBS → EECBS → PIBT → LaCAM → MAPD) | 3.5 |
| Hình 3 | Pseudocode PIBT (Alg. 1) + sơ đồ kế thừa ưu tiên | 3.2 |
| Hình 4 | Instance deadlock của PIBT thuần (minimap) | 3.2, 3.3 |
| Hình 5 | SR theo $N$ (E1) — 2 bản đồ, solver own + external + EECBS | 5.4 |
| Hình 6 | Runtime median ± IQR theo $N$ (log–log kèm $\alpha, R^2$) | 5.4 |
| Hình 7 | SoC/LB theo $N$ (E1) | 5.4 |
| Hình 8 | Ablation swap on/off: SR + SoC (E2) | 5.5 |
| Hình 9 | Anytime LaCAM\*: SoL theo thời gian | 5.7 |
| Hình 10 | Throughput lifelong theo $N$ | 5.8 |
| Hình 11 | Pie/Bar profiler 1 instance | 5.9 |
| Bảng 1 | 5 luật va chạm & metric | 2.2, 2.3 |
| Bảng 2 | Bảng định vị 4 hướng thuật toán | 3.5 |
| Bảng 3 | Unit test 3 TV | 4.7 |
| Bảng 4 | Phần cứng + Peak RSS mọi solver | 5.2, 5.9 |
| Bảng 5 | E3 optimality gap vs EECBS $w=1.0$ | 5.6 |
| Bảng 6 | Mann–Whitney $p$ cho mọi so sánh chính | 5 |

---

## 4. Kịch bản video 20–25 phút (phân theo thành viên)

| # | Phần | Người trình bày | Thời lượng | Nội dung chính |
|---|---|---|---:|---|
| 1 | Mở đầu + phát biểu bài toán | `tv1` | ~3' | Bối cảnh, định nghĩa MAPF, 5 luật (animation 5×5), biến thể lifelong |
| 2 | PIBT | `tv1` | ~4' | Ý tưởng "mượn quyền ưu tiên", demo chạy, reachability, ví dụ không-complete, swap trick |
| 3 | LaCAM & LaCAM\* | `tv2` | ~5' | Cấu hình + DFS + Zobrist, demo giải instance deadlock, completeness, đường anytime |
| 4 | Lifelong MAPD (bonus) | `tv3` | ~3' | Kho warehouse, PIBT-MAPD vs TP, throughput/service time |
| 5 | Hiện thực + demo repo | `tv1` + `tv2` | ~2' | Cấu trúc `src/tv*/`, unit test, 1 lệnh chạy pipeline |
| 6 | Thực nghiệm & kết quả | `tv2` + `tv3` | ~6' | Quy chuẩn 3.3 (seed, 30 lần, median/IQR, Mann–Whitney, peak RSS), E1–E3, gap |
| 7 | Kết luận | `tv1` | ~2' | Đóng góp, tái lập, hướng phát triển |
| — | **Tổng** | | **~25'** | |

**Quy tắc quay:** màn hình chia 2/3 slide + 1/3 demo terminal; mỗi người quay phần mình (git commit riêng); ghép ffmpeg; nén ≤ 500 MB.

---

## 5. Trình tự viết & mốc (khớp lộ trình P0–P4 của PLAN.md)

| Mốc | Việc viết báo cáo | Người |
|---|---|---|
| **P1** (W2–3) | Nháp chương 1–2 + mục 3.1–3.4 (lý thuyết theo paper) song song cài lõi; khung chương 4 | từng TV theo gán ở §2 |
| **P2** (W4–5) | Chương 4 hoàn chỉnh (lõi + unit test + đối chiếu); §5.1–5.3; §5.4–5.5 từ dữ liệu E1/E2; kịch bản video nháp | `tv1` + `tv2` + `tv3` |
| **P3** (W6–7) | §5.6–5.9 (E3, anytime, lifelong, profiler); bảng $p$-value, peak RSS; §5.10, chương 6; chốt câu hỏi mở 1–3, 7 | `tv2` chủ trì, `tv3` thống kê |
| **P4** (W8) | Rà bảng ánh xạ §1 (mọi dòng có chương + trang); tài liệu tham khảo + phụ lục A–E; render PDF; quay + ghép video 20–25' | cả nhóm |

> **Trước khi render bản cuối:** (1) rà từng dòng bảng ánh xạ §1; (2) mọi kết luận so sánh có Mann–Whitney $p$; (3) không nhầm bẫy SoL vs SoC & `initial_runtime_ms` (METRICS §4); (4) số lượt chạy cập nhật con số thật; (5) git log mỗi thành viên có commit riêng.

---

## 6. Nguyên tắc viết chung (giữ cả nhóm đồng nhất)

- **Ngôn ngữ:** tiếng Việt, giải thích như cho học sinh lớp 12 hiểu (định nghĩa đi trước ký hiệu, ví dụ nhỏ trước công thức tổng quát); thuật ngữ chuẩn giữ tiếng Anh (PIBT, SoC, makespan...).
- **Mạch logic chuẩn nghiên cứu:** mỗi chương mở đầu bằng 1 đoạn dẫn dắt từ chương trước; §5.10 quay lại trả lời câu hỏi đặt ra ở §1.4 — không để kết quả "nổi" tách rời vấn đề.
- **Độ cô đọng:** mỗi chương ≤ 7 trang; bảng/hình thay đoạn văn dài; số liệu chính in đậm.
- **Minh chứng:** mọi kết luận định lượng kèm nguồn (số lượt, seed, $p$-value); "nhanh hơn gấp X lần" phải ghi điều kiện đo.
- **Liên kết tái lập:** trỏ tới `config.yaml` + lệnh `run_all.py` để giảng viên chạy lại được.
- **Trích dẫn:** chỉ paper gốc theo Phụ lục "Tài liệu tham khảo" — không trích code gốc làm nguồn lý thuyết.
