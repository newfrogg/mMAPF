# PLAN_TV2.md — Kế hoạch `tv2`: LaCAM + Zobrist + Validator + Profiling (`src/tv2/`)

> **Phụ trách: `tv2` — Đinh Vũ Minh Nhật** (nhánh `feat/tv2`). Tài liệu chung & quy tắc nguồn kiến thức: [PLAN.md](../../PLAN.md).
> **Phụ thuộc `tv1`:** dùng `pibt_step` ([PLAN_TV1.md §4](../tv1/PLAN_TV1.md#4-interface-cung-cấp-cho-tv2-tv3-deadline-cuối-p0)) làm low-level cho LaCAM. **Không cài LaCAM\*** — dữ liệu anytime lấy từ `external/lacam3`.

---

## 1. Mục tiêu

- Tự cài **LaCAM** (DFS trên cây cấu hình, sinh cấu hình kế bằng PIBT của `tv1`, khử trùng bằng Zobrist hashing, quay lui đặt ràng buộc).
- Viết **validator** (đối chiếu 100% với Python validator) và **profiler** (phân tích chi phí trên 1 instance).
- Phân tích lý thuyết: **completeness của LaCAM**, **eventual optimality của LaCAM\***, độ phức tạp.
- Chủ trì chạy **E1, E2, E3** (`run_all.py`) và chốt **câu hỏi mở 1–2**.

---

## 2. Tài liệu tham khảo

- **Paper (chính — quy tắc [PLAN.md §1](../../PLAN.md#1-quy-tắc-nguồn-kiến-thức-bắt-buộc--mục-53)):**
  - Okumura (AAAI 2023, [arXiv:2305.03632](https://arxiv.org/abs/2305.03632)): DFS trên cây cấu hình & chứng minh completeness; mục LaCAM\* chỉ đọc lấy lý thuyết.
  - Okumura (AAMAS 2024): đọc lướt kỹ thuật tối ưu (không cài lại). Zobrist (1970): XOR hashing 64-bit. Li et al. (AAAI 2021, EECBS): đọc lướt phục vụ viết đối chiếu.
- **Repo:** [METRICS.md](../../METRICS.md) (§3 đồng hồ đo, §4 bẫy SoL vs SoC), [README.md §5.2](../../README.md#5-script-đối-chiếu-bản-gốc-benchmarkscompare_with_referencepy) (JSON contract), [ours_stub_solver.py](../../benchmarks/ours_stub_solver.py), [run_all.py](../../benchmarks/run_all.py), [compare_with_reference.py](../../benchmarks/compare_with_reference.py), [BENCHMARK.md](../../BENCHMARK.md), [PLAN_TV1.md §4](../tv1/PLAN_TV1.md#4-interface-cung-cấp-cho-tv2-tv3-deadline-cuối-p0).
- ⛔ **Cấm đọc khi cài lõi:** `external/lacam3/lacam3/src/` (chỉ đọc CLI flags ở README của `lacam3` và chạy `external/lacam3/build/main`).

---

## 3. Công việc chi tiết

| # | Module / Việc | Giai đoạn | Nội dung & Tiêu chí xong (DoD) |
|---|---|---|---|
| 1 | `zobrist_hash.h/.cpp` | P1 | Bảng ngẫu nhiên 64-bit `(cell, agent)`, hash cấu hình = XOR. *Đạt:* cùng cấu hình → cùng hash. |
| 2 | `hnode.h/.cpp`, `lnode.h/.cpp` | P1 | `HNode` (cấu hình + danh sách con) và `LNode` (ràng buộc từng agent khi mở rộng). |
| 3 | `lacam.h/.cpp` | P1 | Stack DFS (`OPEN`), sinh cấu hình kế bằng `pibt_step` của `tv1`, Zobrist dedup, quay lui. *Đạt:* giải được instance deadlock của `tv1`. |
| 4 | `validator.h/.cpp` | P1 | Kiểm tra 5 luật hợp lệ. *Đạt:* khớp 100% `run_all.validate_trajectory` trên tập test ngẫu nhiên. |
| 5 | `profiler.h/.cpp` | P2 | Trên **1 instance**: % thời gian cho BFS / PIBT / hash / cấp phát + đếm `HNode`, `LNode`, vòng lặp. |
| 6 | JSON I/O + Chủ trì E1–E3 | P2 | Hợp chuẩn JSON, đăng ký vào `run_all.py`, đối chiếu `--ref lacam3_lacam_swap` (3 → 30 seed); chốt câu hỏi 1–2 sau E3 pilot. |
| 7 | Unit test & Báo cáo | Song song | Đủ unit test (§5) + phần lý thuyết (§7). |

---

## 4. Nhận từ `tv1`

Include trực tiếp `map_loader.h`, `dist_table.h`, `pibt.h` ([PLAN_TV1.md §4](../tv1/PLAN_TV1.md#4-interface-cung-cấp-cho-tv2-tv3-deadline-cuối-p0)). Nếu interface chưa xong ở đầu P1, dùng tạm stub `pibt_step` đơn giản để dựng việc 1–2 trước khi ghép bản thật.

---

## 5. Unit test (Bắt buộc — mục 5.3)

- `Zobrist`: cùng cấu hình → cùng hash; cấu hình khác → khác hash (thử nhiều seed).
- `Validator`: khớp 100% kết quả với `run_all.validate_trajectory`.
- `Validity`: mọi bước cấu hình do LaCAM sinh ra trên instance nhỏ đều không va chạm.
- `Completeness (chéo)`: giải thành công chính instance deadlock mà PIBT thuần của `tv1` bị kẹt.

---

## 6. Đối chiếu với bản gốc

```bash
python3 benchmarks/compare_with_reference.py \
  --ref lacam3_lacam_swap --ours-cmd "src/tv2/build/lacam {instance}" \
  --ours-name tv2_lacam --map random-32-32-20 --ns 50,100 --seeds 1,2,3 --time-limit 10
```

---

## 7. Nội dung báo cáo phụ trách

- **Completeness của LaCAM:** chứng minh không bỏ sót nhánh (paper) + thực nghiệm thắng instance deadlock của `tv1`.
- **Eventual optimality của LaCAM\*:** cơ chế rewiring kiểu Dijkstra (lý thuyết) + đường anytime từ `external/lacam3` (E1, E2).
- **Độ phức tạp & Profiling:** chi phí $O(N \log N)$/iteration + bộ nhớ theo `HNode` + bảng phân rã thời gian (1 instance).
- **Mở rộng quy mô & Gap:** phân tích hệ số **log–log $\alpha, R^2$** (E1) và bảng **Optimality Gap** (E3).

---

## 8. Mốc thực hiện, Câu hỏi mở & DoD

- **Câu hỏi mở chủ trì:** Câu 1 (giữ $N=40$ trên `room-64-64-8` khi EECBS w=1.0 tốn `1,28 s`?), Câu 2 (thêm LaCAM\* external vào E3?) — chốt ngay tại E3 pilot.
- **Lộ trình:** **P0** nhận interface `tv1`, dựng khung Zobrist/HNode → **P1** việc 1–4, unit test, pilot 3 seed → **P2** profiler, đối chiếu 30 seed, chủ trì E1/E2 & E3 pilot → **P3** chạy E3, anytime external, phân tích → **P4** hoàn tất PDF & video.
- **DoD:** ☐ `src/tv2/build/lacam` pass JSON contract & `validated=True` · ☐ Unit test pass + vượt instance deadlock · ☐ Đối chiếu `random-32-32-20` (30 seed) & E1 pilot $N=1.000$ đạt SR ~99–100% · ☐ Có bảng profiler 1 instance + đầy đủ phần báo cáo (§7).