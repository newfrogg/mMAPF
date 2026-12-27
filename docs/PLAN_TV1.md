# PLAN_TV1.md — Kế hoạch `tv1`: PIBT + Swap Trick + Backward BFS (`src/tv1/`)

> **Phụ trách: `tv1` — Nguyễn Lê Gia Hinh** (nhánh `feat/tv1`). Tài liệu chung & quy tắc nguồn kiến thức: [PLAN.md](../../PLAN.md).
> **`tv1` là critical path:** `tv2` dùng PIBT làm low-level cho LaCAM, `tv3` dùng core PIBT cho Lifelong MAPD — hạn giao interface: **cuối P0 (tuần 1)**.

---

## 1. Mục tiêu

- Tự cài lõi **PIBT đầy đủ** (kế thừa ưu tiên + quay lui) và **Swap Trick** (có cờ `--swap on/off` phục vụ ablation E2).
- Cung cấp thư viện C++17 dùng chung (`map_loader`, `dist_table`, `pibt`) cho `tv2`, `tv3`.
- Viết phần lý thuyết PIBT: **reachability**, chứng minh **không complete**, độ phức tạp.

---

## 2. Tài liệu tham khảo

- **Paper (chính — quy tắc [PLAN.md §1](../../PLAN.md#1-quy-tắc-nguồn-kiến-thức-bắt-buộc--mục-53)):**
  - Okumura et al. (AIJ 2022, [arXiv:1901.11282](https://arxiv.org/abs/1901.11282)): Algorithm 1 (PIBT), Algorithm 4 (Swap Trick), chứng minh reachability.
  - Stern et al. (SoCS 2019, [arXiv:1906.08291](https://arxiv.org/abs/1906.08291)): luật va chạm & format `.map`/`.scen`.
- **Repo:** [README.md](../../README.md) (§1 luật chơi, §5.2 JSON contract), [METRICS.md](../../METRICS.md) (§2.2 5 luật validator), [ours_stub_solver.py](../../benchmarks/ours_stub_solver.py) (template I/O), [compare_with_reference.py](../../benchmarks/compare_with_reference.py), [config.yaml](../../benchmarks/config.yaml), [BENCHMARK.md](../../BENCHMARK.md) (Phụ lục A).
- ⛔ **Cấm đọc khi cài lõi:** `external/pibt2/pibt2/src/` (chỉ chạy binary `external/pibt2/build/mapf` để đối chiếu).

---

## 3. Công việc chi tiết

| # | Module / Việc | Giai đoạn | Nội dung & Tiêu chí xong (DoD) |
|---|---|---|---|
| 1 | `map_loader.h/.cpp` | P0 | Parse `.map` (header 3 hoặc 4 dòng) và `.scen` (9 cột). *Đạt:* đọc đúng toàn bộ `data/sample/`. |
| 2 | `dist_table.h/.cpp` | P0 | Backward BFS từ từng goal (`dist[cell]`). *Đạt:* unit test khớp BFS thuận trên map có cản. |
| 3 | `pibt.h/.cpp` | P0–P1 | RNG seed tie-breaking; sắp xếp ưu tiên mỗi bước; đệ quy `pibt(u, i)`. *Đạt:* không va chạm đỉnh/cạnh. |
| 4 | `swap_trick.h/.cpp` | P1 | Cài Algorithm 4 kèm cờ `--swap on/off`. *Đạt:* hai chế độ cho kết quả khác nhau trên map ngõ cụt (E2). |
| 5 | `main.cpp` + JSON I/O | P1 | Vòng lặp tới khi đủ goal hoặc `max_timestep` (`solved=0`), đo `steady_clock` ms thực theo JSON contract. *Đạt:* pass `compare_with_reference.py` (`validated=True`). |
| 6 | Đối chiếu & Benchmark | P1–P2 | `--ref pibt2_pibt` trên `random-32-32-10` ($N=10,20$): 3 seed → 30 seed; chạy E1, E2 (ablation), E3. |
| 7 | Unit test & Báo cáo | Song song | Đủ 4 unit test (§5) + phần lý thuyết (§7). |

---

## 4. Interface cung cấp cho `tv2`, `tv3` (Deadline: cuối P0)

```text
map_loader.h  → struct Map { width, height, grid, is_free(x, y) }
dist_table.h  → class DistTable   // dựng nhẹ/nhanh theo goal mới cho tv3 (lifelong đổi goal liên tục)
pibt.h        → Config pibt_step(const Map&, const std::vector<DistTable>&, const Config& cur, RNG& rng)
```

- P0 hoàn tất khung header + `map_loader`/`dist_table` để `tv2`, `tv3` bắt đầu tích hợp sớm; hoàn chỉnh `pibt_step` ở P1.
- Binary benchmark (`src/tv1/build/pibt`): nhận file JSON `{instance}` + cờ `--swap on/off --seed --time-limit`, xuất JSON ra stdout.

---

## 5. Unit test (Bắt buộc — mục 5.3)

- `DistTable`: khớp với BFS thuận trên bản đồ có vật cản.
- `Seed`: cùng seed cho cùng thứ tự ưu tiên và cùng kết quả.
- `Validity`: 100 lượt ngẫu nhiên pass 5 luật của `validate_trajectory`.
- `Deadlock`: instance nhỏ bẫy PIBT thuần (kẹt dù có nghiệm) — chuyển giao `tv2` chứng minh completeness của LaCAM.

---

## 6. Đối chiếu với bản gốc

```bash
python3 benchmarks/compare_with_reference.py \
  --ref pibt2_pibt --ours-cmd "src/tv1/build/pibt {instance}" \
  --ours-name tv1_pibt --map random-32-32-10 --ns 10,20 --seeds 1,2,3 --time-limit 10
```

---

## 7. Nội dung báo cáo phụ trách

- **Reachability:** chứng minh từ Algorithm 1 + kết quả kiểm chứng 100 lượt ngẫu nhiên.
- **Tính không complete:** ví dụ instance deadlock + đồ thị suy giảm `SR` theo mật độ $N$.
- **Độ phức tạp:** trung bình $O(N \log N)$/bước + phân tích worst-case đệ quy.
- **Ablation Swap Trick (E2):** bảng so `SR`, `SoC` khi bật vs tắt swap kèm Mann–Whitney $p$.

---

## 8. Mốc thực hiện, Câu hỏi mở & DoD

- **Câu hỏi mở tham gia:** Câu 4 (chốt cơ chế dùng chung PIBT với `tv3`), Câu 5 (`empty-8-8`), Câu 6 (timeline).
- **Lộ trình:** **P0** việc 1–3 & khung interface (§4) → **P1** việc 4–5, unit test, pilot 3 seed → **P2** đối chiếu 30 seed, chạy E1/E2 ablation, viết lý thuyết → **P3** số liệu E3, rà soát bảng → **P4** hoàn tất PDF & video.
- **DoD:** ☐ Build sạch `-j2`, `src/tv1/build/pibt` pass JSON contract & `validated=True` · ☐ 4 unit test pass · ☐ Đối chiếu 30 seed PASS/WARN cùng xu hướng · ☑ `tv2`/`tv3` include được header (`tv2` dùng `pibt_step_constrained`, `tv3` dùng `pibt_step_ordered` phục vụ MAPD Algorithm 3 — A1, 2026-11-29) · ☐ Hoàn thành phần báo cáo (§7).