# MERGE.md — Hợp nhất lõi PIBT: tv2 + tv3 cùng chạy trên core `tv1` (hướng A1)

> **Ngày soạn:** 2026-11-29
> **Trạng thái:** kiến trúc A1 đã chốt với điều phối viên — **chờ biên bản họp nhóm** (DISCUSS §7, câu hỏi mở #4) trước khi thực thi.
> **Phạm vi:** tv1 (+1 API, additive-only) · tv3 (đổi adapter) · **tv2: 0 dòng code đổi**.
> **Tài liệu liên quan:** `PLAN.md` (câu hỏi mở #4) · `src/tv1/pibt.h` · `src/tv3/pibt_step.cpp` · `DISCUSS.md` (D09, D10, D17, D20) · `docs/report_outline.md` §4.5.

---

## 0. Mục tiêu: trạng thái hiện tại → trạng thái đích

**Ý tưởng chính trong 1 câu:** cả repo chỉ còn **MỘT bản lõi PIBT — của tv1**. tv2 gọi nó qua `pibt_step_constrained` (đã có từ trước, giữ nguyên); tv3 gọi qua API mới `pibt_step_ordered` (quy tắc ưu tiên Algorithm 3 do tv3 tự tính rồi "bơm" vào).

| Thành phần | Hiện tại (main `d80ef88`) | Sau merge (A1) |
|---|---|---|
| `src/tv1/pibt.cpp` | Alg. 1 (`pibt_step`) + bản constrained cho tv2 | **+ `pibt_step_ordered`** (~50–60 dòng, chỉ thêm) |
| tv2 | đã dùng core tv1 (`pibt_step_constrained`, `make_initial_config`, `DistTableCache`) | **KHÔNG ĐỔI** — rebuild + chạy lại 4 unit test làm cổng regression |
| `src/tv3/pibt_step.cpp` | recursion PIBT cục bộ 37 dòng (bản thứ 2) | **adapter ~60–80 dòng** gọi tv1 core; xoá recursion cục bộ |
| Số bản lõi PIBT trong repo | 2 (tv1 + tv3 cục bộ) | **1** (duy nhất tv1) |

Lợi ích phụ: docs gốc 14/11 được viết cho hướng "tv3 dùng tv1" nên `PLAN_TV3 §4`, `report_outline §4.5`, dòng "thư viện dùng chung" trong `PLAN.md` **tự đúng lại** — chỉ cần chỉnh ~4 chỗ nhỏ (mục §7).

---

## 1. Kiến trúc A1 — tách mechanism khỏi policy

Lõi PIBT gồm 2 phần thuộc về 2 nơi khác nhau:

| Phần | Nội dung | Thuộc về |
|---|---|---|
| **Mechanism** (cách phân xử tranh chấp) | sinh candidate → sắp theo khoảng cách → priority inheritance → backtracking → swap | **tv1** (`PibtSolverStep`, `pibt_rec` — `src/tv1/pibt.cpp`) |
| **Policy** (ai được ưu tiên trước) | Algorithm 3: task-assigned > free → aging → tie | **tv3** (6 dòng sẵn có tại `src/tv3/pibt_step.cpp:9-12`) |

**Vì sao bắt buộc phải sửa cả hai bên (không chọn được 1 trong 2):**

- **Chỉ sửa tv3 → bất khả thi.** Quy tắc ưu tiên nằm KẸT BÊN TRONG `run_impl` (`pibt.cpp:130-137`): priority bị ghi đè mỗi bước theo rule "ở đích → reset epsilon, chưa ở đích → +1" (Algorithm 1). Không có tham số nào để inject rule "task-assigned > free" của Algorithm 3.
- **Chỉ sửa tv1 → sai lớp.** Dồn toàn bộ logic MAPD (task state, aging) vào thư viện MAPF one-shot; mọi chỉnh rule sau này của tv3 phải qua code của tv1.

**2的发 hiện thuận lợi khi đọc code (đã核查):**

1. `pibt_rec` **không đọc priority nào cả** — chỉ duy nhất khối 8 dòng trong `run_impl` tính priority + sort. → Thêm entry point mới là thay đổi **additive, siêu an toàn**.
2. `DistTableCache` của tv1 **vốn đã lazy per-goal** (`dist_table.h:34-53`: "computing backward BFS once per goal") — chính tv2 đang dùng (`tv2/main.cpp:141`). → Objection "tv1 eager BFS" không còn; tv3 đổi goal cho agent = hoán đổi `DistTable` O(1), BFS tính 1 lần mỗi goal riêng biệt (warehouse ≤ ~352 endpoint → chi phí bounded). → **D09 tự giải quyết.**

---

## 2. Vì sao A1, không phải A2/A3

| Tiêu chí | **A1: order-injection** ✅ | A2: `pibt_step_mapd` trong tv1 | A3: refactor tách core |
|---|---|---|---|
| tv1 sửa | +~50–60 dòng (1 hàm mới) | +~80–100 dòng (hàm + struct task state) | viết lại `pibt_step` + class |
| tv3 sửa | adapter ~60–80 dòng | gọi trực tiếp, gầy nhất | adapter |
| **Ảnh hưởng tv2** | **0 dòng — rebuild + rerun 4 test** | 0 dòng — như A1 | ⚠️ đụng đúng hàm tv2 dùng → phải verify lại, re-run so sánh |
| Layering | mechanism (tv1) / policy (tv3) — sạch | domain MAPD ngấm vào thư viện MAPF | sạch nhưng rủi ro regression |
| Bảo trì sau này | tv3 tự chỉnh rule, không đụng tv1 | mỗi chỉnh rule = commit vào tv1 | ai cũng ngại đụng |
| Interface tv1 | ổn định (tham số = dữ liệu tổng quát) | phình theo nhu cầu MAPD | ổn định |
| Authorship (mục 6) | tách rõ: commit tv1 = Hinh, commit tv3 = Hòa | phần lớn dồn vào Hinh | tranh nhau |
| Risk | thấp (additive, gate tv2 rõ) | thấp nhưng scope creep | **cao → LOẠI** |

---

## 3. Quy tắc BẮT BUỘC (bảo vệ tv2)

1. **Additive-only ở tv1:** chỉ THÊM khai báo/hàm/method; KHÔNG sửa, KHÔNG xoá dòng nào trong `pibt_step`, `pibt_step_constrained`, các method hiện có của `PibtSolverStep`, `Config`, `make_initial_config`, `map_loader.*`, `dist_table.*`.
2. **Đặt code mới trong file ĐANG CÓ** (`pibt.h`, `pibt.cpp`, `tests/test_tv1.cpp`) — KHÔNG tạo file nguồn mới. Lý do: `src/tv2/CMakeLists.txt:18-23` liệt kê cứng nguồn của `tv1_core` (`map_loader.cpp, dist_table.cpp, swap_trick.cpp, pibt.cpp`); tạo file mới sẽ buộc phải sửa CMakeLists của tv2 → vi phạm ràng buộc. Code nằm trong `pibt.cpp` hiện có thì tv2 chỉ cần rebuild.
3. **Danh sách tv2 đang dùng từ tv1 (cấm đụng):**

| tv2 đang dùng | Vị trí tv2 |
|---|---|
| `pibt_step_constrained` | `src/tv2/lacam.cpp:130` |
| `make_initial_config` | `src/tv2/lacam.cpp:80`, tests |
| `Config` (pos/priority/epsilon) | `src/tv2/hnode.h:13` |
| `DistTable` + `DistTableCache` + `build_dist_tables` | `src/tv2/main.cpp:141-142` |
| `Map`/`Cell`/`load_map`/`make_map_from_grid` | khắp tv2 |

4. **Nguồn kiến thức (PLAN.md §1):** code mới chỉ dựa trên paper (Okumura et al., AIJ 2022, arXiv:1901.11282 — Alg. 1 và Alg. 3) và code nội bộ nhóm. tv3 đọc code tv1 là **hợp lệ** (chia sẻ nội bộ). Cấm đọc `external/*/src/`.
5. **Git:** phân nhánh từ local `main` (`d80ef88`). Remote đang ở `1f08ce2` (đã revert theo yêu cầu) — **KHÔNG push khi chưa được phép**. Mỗi thành viên commit bằng identity riêng (mục 6 đề bài; hiện các commit cũ đều là `newfrogg`).

---

## 4. Bản spec chi tiết

### 4.1 API mới của tv1 — `pibt_step_ordered`

Thêm vào cuối `src/tv1/pibt.h` (chỉ khai báo mới, không đụng phần cũ):

```cpp
// Single-step PIBT with an externally supplied processing order (policy
// injection point, e.g., for MAPD per Okumura et al., AIJ 2022, Alg. 3).
// `order` must be a permutation of [0, N); agents are served in the given
// order (order[0] = highest priority). Unlike pibt_step, NO internal priority
// update happens: the caller fully owns the priority policy.
// dist_tables[i] must be built for agent i's CURRENT goal.
// use_swap defaults to false: the MAPD variant (Alg. 3) has no swap step.
// Only out.pos is meaningful (priority/epsilon are untouched/unused).
Config pibt_step_ordered(
    const Map& map,
    const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& cur_pos,
    const std::vector<int>& order,
    std::mt19937& rng,
    bool use_swap = false,
    StepStats* stats = nullptr);
```

Thêm vào `src/tv1/pibt.cpp` (trong anonymous namespace có sẵn + 1 entry point cuối file):

```cpp
namespace {
void validate_ordered_inputs(
    const Map& map, const std::vector<DistTable>& dist_tables,
    const std::vector<Cell>& cur_pos, const std::vector<int>& order) {
  // map hợp lệ (giống validate_pibt_inputs); n >= 1;
  // dist_tables.size() == n == cur_pos.size() == order.size();
  // order là hoán vị của [0, n) (kiểm bằng seen[] hoặc sort+tạo iota).
}
}  // namespace

Config pibt_step_ordered(...) {
  validate_ordered_inputs(map, dist_tables, cur_pos, order);
  Config cur;                       // Config tối giản: run_ordered chỉ đọc cur.pos
  cur.pos = cur_pos;
  PibtSolverStep step(map, dist_tables, cur, rng, use_swap, stats);
  return step.run_ordered(order);   // method MỚI trong class, như run_impl
}                                   // nhưng bỏ khối cập nhật priority
                                    // (pibt.cpp:130-137) và khối sort (139-148),
                                    // duyệt trực tiếp `order` gọi pibt_rec(i, -1)
```

Method mới trong class `PibtSolverStep` (kề `run_impl`, không sửa method cũ):

```cpp
Config run_ordered(const std::vector<int>& order) {
  for (int i : order) {
    if (!assigned_[static_cast<std::size_t>(i)]) {
      pibt_rec(i, -1);
    }
  }
  validate_step_invariants(map_, cur_.pos, next_pos_);
  Config out;
  out.pos = std::move(next_pos_);
  return out;
}
```

Ghi chú hiện thực: constructor của `PibtSolverStep` chỉ validate `cur.pos` (free + không trùng) nên Config tối giản `{pos}` dùng được; đường đi mới **không đọc** `cur_.priority`/`cur_.epsilon` — đây chính là điểm giúp tv2 an toàn tuyệt đối.

### 4.2 Unit test mới của tv1 (thêm case vào `src/tv1/tests/test_tv1.cpp`)

1. **External order được tôn trọng:** hành lang ngang `...` 3 ô, 2 agent start 2 đầu, goal 2 đầu đối diện (xung đột đổi chỗ kinh điển); gọi với `order=[0,1]` rồi `order=[1,0]` → xác minh agent ưu tiên đi trước được phục vụ trước, kết quả thỏa invariant (không va chạm, không swap cạnh).
2. **Validation:** `order` thiếu/thừa phần tử hoặc trùng chỉ số → throw.
3. **Determinism:** cùng seed gọi 2 lần → cùng kết quả.

### 4.3 Adapter của tv3 — viết lại `src/tv3/pibt_step.cpp`

**Giữ nguyên:** chữ ký `Stepper` (trong `model.h`), quy tắc Algorithm 3 (6 dòng order), toàn bộ `task_generator`, `assignment`, `lifelong_loop` (chỉ ~8 dòng khởi tạo), `main.cpp`, các test hiện có.

**Đổi:** phần recursion cục bộ → gọi `tv1::pibt_step_ordered`; per-agent `DistTable` quản qua `DistTableCache` của tv1.

```cpp
// src/tv3/pibt_step.h — đổi free function thành factory giữ context
#pragma once
#include "model.h"
#include "pibt.h"        // tv1 core (map_loader.h, dist_table.h theo include chain)
#include "dist_table.h"

namespace tv3 {
// Builds the default stepper on top of the TV1 PIBT core (A1).
// Owns: tv1::Map (built once via make_map_from_grid), DistTableCache
// (lazy per-goal backward BFS), per-agent DistTable (O(1) swap on new goal).
Stepper make_core_stepper(const ::Map& core_map);
}
```

```cpp
// src/tv3/pibt_step.cpp — nội dung chính (viết lại hoàn toàn)
namespace tv3 {
Stepper make_core_stepper(const ::Map& core_map) {
  auto cache = std::make_shared<::DistTableCache>(core_map);
  auto tables = std::make_shared<std::vector<::DistTable>>();
  return [core_map, cache, tables]
      (const Map& map, DistTable&, const Config& cur,
       const std::vector<Agent>& agents, RNG& rng) -> Config {
    const int n = static_cast<int>(cur.size());
    if (static_cast<int>(tables->size()) != n) tables->assign(n, ::DistTable{});

    // 1) POLICY — Algorithm 3 (giữ NGUYÊN rule của tv3, pibt_step.cpp:7-12 cũ):
    //    task-assigned > free → age giảm dần → tie (đã shuffle trước)
    std::vector<int> order(n);
    std::iota(order.begin(), order.end(), 0);
    std::shuffle(order.begin(), order.end(), rng);
    std::stable_sort(order.begin(), order.end(), [&](int a, int b) {
      if ((agents[a].task >= 0) != (agents[b].task >= 0))
        return agents[a].task >= 0;
      return agents[a].age != agents[b].age
          ? agents[a].age > agents[b].age : agents[a].tie > agents[b].tie;
    });

    // 2) Chuẩn bị dữ liệu cho core tv1: cell phẳng -> Cell, bảng goal theo agent
    std::vector<::Cell> cur_cells(n);
    for (int i = 0; i < n; ++i) {
      cur_cells[i] = ::Cell{cur[i] % map.width, cur[i] / map.width};
      ::Cell goal{agents[i].goal % map.width, agents[i].goal / map.width};
      if (!((*tables)[i].goal() == goal)) (*tables)[i] = cache->get(goal);  // O(1)
    }

    // 3) MECHANISM — lõi PIBT duy nhất của repo (tv1):
    Config next = ::pibt_step_ordered(core_map, *tables, cur_cells, order, rng);

    // 4) Cell -> cell phẳng trả về cho lifelong_loop
    Config out(n);
    for (int i = 0; i < n; ++i) out[i] = next.pos[i].y * map.width + next.pos[i].x;
    return out;
  };
}
}  // namespace tv3
```

Sửa kèm trong `src/tv3/lifelong_loop.cpp` (~8 dòng, khối khởi tạo đầu `simulate`):

```cpp
::Map core_map = ::make_map_from_grid(map.width, map.height, map.grid);  // 1 lần
if (!stepper) stepper = make_core_stepper(core_map);
```

(Tham số `DistTable&` của Stepper giữ nguyên trong chữ ký cho tương thích; adapter không dùng nó — assignment vẫn dùng `DistTable` của tv3 như cũ.)

**CMake `src/tv3/CMakeLists.txt`** — copy đúng khối từ `src/tv2/CMakeLists.txt:15-25`:

```cmake
set(TV1_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../tv1")
if(NOT TARGET tv1_core)
  add_library(tv1_core STATIC
    ${TV1_DIR}/map_loader.cpp
    ${TV1_DIR}/dist_table.cpp
    ${TV1_DIR}/swap_trick.cpp
    ${TV1_DIR}/pibt.cpp
  )
  target_include_directories(tv1_core PUBLIC ${TV1_DIR})
endif()
# ...
target_link_libraries(tv3_core PUBLIC tv1_core)
```

Lưu ý: phải **reconfigure** (`cmake -S src/tv3 -B src/tv3/build -DCMAKE_BUILD_TYPE=Release`) sau khi sửa CMakeLists, không chỉ build lại.

### 4.4 Bảng ánh xạ kiểu tv3 ↔ tv1

| tv3 | tv1 | Cách chuyển | Chi phí |
|---|---|---|---|
| cell phẳng `int` (`y*width+x`) | `Cell{x, y}` | `Cell{v % w, v / w}` và ngược lại | O(1) mỗi phần tử |
| `tv3::Map` (`width, height, grid` '#'/'.' ) | `::Map` | `make_map_from_grid(width, height, grid)` — đã có sẵn (`map_loader.h:99`) | 1 lần mỗi simulation |
| `tv3::DistTable` (lazy, dùng cho assignment) | `::DistTableCache` (lazy per-goal) | **movement** dùng của tv1; **assignment** giữ của tv3 (vòng này) | — |
| `tv3::RNG` = `std::mt19937` | `std::mt19937&` | truyền thẳng | — |
| `Config` = `std::vector<int>` | `Config{pos,...}` | chỉ dùng trường `pos` | — |

Chú ý ký tự: tv1 nhận free = `'.'/G/S`, blocked = '@/T/#/O/W` → grid `'.'/'#'` của tv3 tương thích ngay.

### 4.5 Ngoài phạm vi (Phase 2, nhóm quyết sau)

- Gộp luôn `tv3::DistTable` (đang phục vụ assignment) vào `DistTableCache` của tv1 → giảm trùng lặp, nhưng phải đổi chữ ký `assignment.cpp` + test. **Không làm vòng này** để giữ rủi ro tối thiểu cho tv2 và tv3.
- Bật `use_swap` cho MAPD: paper Alg. 3 không có swap → giữ default `false` (khớp Q15: library default off).

---

## 5. Kế hoạch 6 bước

| Bước | Việc | Author | Nhánh/commit | Cổng kiểm tra |
|---|---|---|---|---|
| 0 | Họp: đóng câu hỏi mở #4 = "tv3 dùng core tv1 (A1)"; ghi biên bản `DISCUSS §7`; đóng D09, D10; chốt đề xuất D17/D20 | cả nhóm | — | biên bản có chữ đủ 3 người |
| 1 | tv1: `pibt_step_ordered` + validation + 1 unit test mới | **Hinh** | `feat/tv1-ordered-step` từ `main` | G1 |
| 2 | Gate tv2: rebuild `tv1_core` → chạy lại `tv2_tests` | người trực meeting (ai cũng chạy được) | — | G2 |
| 3 | tv3: adapter + factory + CMake + xoá recursion cục bộ | **Hòa** | `feat/tv3-tv1-core` từ `main` (SAU khi bước 1 merge) | G3 |
| 4 | Pilot exp4-style N=30 | Hòa | — | G4 |
| 5 | Docs sync 4 chỗ + fix metric + merge tv3 về `main` | Hòa | docs commit | G5 |

**Chi tiết từng bước:**

**Bước 1 — tv1 (Hinh, ~2–3h):** sửa `pibt.h` (+khai báo), `pibt.cpp` (+`validate_ordered_inputs`, +`run_ordered`, +entry point), `tests/test_tv1.cpp` (+3 case ở §4.2). Commit: `tv1: add pibt_step_ordered for external priority policy (A1, MERGE.md)`. Không đụng dòng nào khác. Xong merge về `main`.

**Bước 2 — gate tv2 (~15p):**
```sh
cmake --build src/tv2/build -j2 && ./src/tv2/build/tv2_tests
```
Kỳ vọng 4/4 PASS **nguyên kết quả** (đường đi code bit-identical). KHÔNG re-benchmark E1 cho tv2.

**Bước 3 — tv3 (Hòa, ~3–4h):** viết lại `pibt_step.cpp/.h` theo §4.3; sửa ~8 dòng `lifelong_loop.cpp`; sửa `CMakeLists.txt` theo §4.3; **xoá recursion cục bộ** (37 dòng cũ đã thay bằng adapter); reconfigure + build. Commit: `tv3: adopt tv1 PIBT core via pibt_step_ordered (A1, closes PLAN.md Q4)`.

**Bước 4 — pilot (~30p):** chạy đúng tham số exp4:
```python
ra.run_lifelong_json_command('tv3_lifelong', ..., 'data/sample/warehouse.map', 30, 1, 1.0, 500, 500, 5)
```
Kỳ vọng: `solved=1`, `validated=True`, **tp ≥ 0.90** (mục tiêu ~0.93; external 0.95), service_time cùng bậc ~30–35. Số có lệch nhẹ so với bản cục bộ cũ là BÌNH THƯỜNG (tv1 core tiêu thụ rng theo pattern khác: 1 lần gọi `rng_()` mỗi candidate — determinism theo seed vẫn đảm bảo, replay test sẽ xác minh).

**Bước 5 — docs sync (~1–1.5h):** theo mục §7 + fix metric + merge nhánh tv3 về `main`.

---

## 6. Ma trận kiểm chứng

| Gate | Nội dung | Lệnh | Kỳ vọng |
|---|---|---|---|
| **G1** (tv1) | 5 suite cũ + header smoke + test mới | `cmake --build src/tv1/build -j2 && ./src/tv1/build/tv1_tests && ./src/tv1/build/tv_header_smoke` | PASS **nguyên kết quả** (cùng seed) + test mới PASS |
| **G2** (tv2) | regression sau khi tv1_core rebuild | `cmake --build src/tv2/build -j2 && ./src/tv2/build/tv2_tests` | 4/4 PASS nguyên kết quả |
| **G3** (tv3) | unit + integration sau khi đổi core | `cmake -S src/tv3 -B src/tv3/build -DCMAKE_BUILD_TYPE=Release && cmake --build src/tv3/build -j2 && ./src/tv3/build/tv3_tests && python3 benchmarks/tests/test_tv3.py` | 4 nhóm C++ (TaskGenerator, Assignment, Metrics, Collision-free — nhóm cuối giờ exercised core tv1 thật) + 3 Python PASS + determinism/replay PASS |
| **G4** (pilot) | chất lượng giải MAPD | bước 4 | tp ≥ 0.90, solved=1, validated=True |
| **G5** (pipeline) | smoke end-to-end | `python3 benchmarks/run_all.py --smoke && python3 benchmarks/analyze_and_plot.py` | 20/20 lượt validated + report/4 plots sinh đủ |

Nếu G2 fail → **dừng toàn bộ**, xem lại nguyên tắc additive-only (chắc chắn có dòng cũ bị đụng). Không được tiến bước 3 khi G2 chưa xanh.

---

## 7. Việc docs kèm theo + các điểm DISCUSS cần đóng

| File | Chỗ | Việc |
|---|---|---|
| `src/tv3/PLAN_TV3.md` | §9 | Xoá đoạn *"Replace that adapter when TV1 is available"* → ghi: "Đã đổi sang core tv1 qua `pibt_step_ordered` (A1, 2026-11-29)" |
| `src/tv3/PLAN_TV3.md` | §1 dòng 4, §3 việc 3, §4 | "Phụ thuộc tv1 NẾU CHỌN..." → "Đã chốt: CÓ"; chi tiết hóa 3 thứ nhận từ tv1: `make_map_from_grid`, `DistTableCache`, `pibt_step_ordered` |
| `src/tv1/PLAN_TV1.md` | DoD | "tv2/tv3 include được header" — tv3 nay đúng; chú thích API mới phục vụ MAPD |
| `PLAN.md` | câu hỏi mở #4 + dòng tv1 | Đóng: "tv3 dùng core tv1 (A1)"; dòng "thư viện dùng chung tv2, tv3" nay đúng |
| `DISCUSS.md` | D09, D10, §7 | D09 đóng (dùng chung `DistTableCache` lazy); D10 đóng (mechanism ở tv1 / policy Algorithm 3 ở adapter tv3); §7 biên bản họp |
| `README.md` §5.2 + `BENCHMARK.md` §2.1 | contract lifelong | Thêm `pickup_locations` + `parking_locations` vào JSON input (đối chiếu `run_all.py:parse_mapd_locations`) — **việc bắt buộc dù chọn hướng nào** |
| `docs/report_outline.md` | §4.5 | "dùng core PIBT tv1" — nay đúng, chỉ cần duyệt lại |

**Fix metric kèm theo (đề xuất — chốt tại họp, mục D17/D20):** `run_all.py:554` đang đặt `denom = makespan` cho external trong khi own chia theo `horizon` → mismatch sẽ gây hiểu sai ở smoke (`task_num=200 < T=500`; ext bị tính `solved=0`, tp phình 0.79 vs own 0.4). **Đề xuất mặc định:** đổi `denom = max_timestep` cho external để hai bên đồng nghĩa; kèm cân nhắc `smoke: task_num 200 → 500` cho khớp horizon.

---

## 8. Rủi ro & phương án thoát

| # | Rủi ro | Biểu hiện | Khắc phục |
|---|---|---|---|
| R1 | tv1 core tiêu thụ rng theo pattern khác bản cũ → số pilot lệch | tp ra ngoài ~0.90–0.95 | Nếu < 0.90: debug thứ tự order + swap bảng goal trước khi kết luận; tạm chấp nhận ≥ 0.90 |
| R2 | Adapter quên đổi bảng goal khi agent nhận task mới | agent đi sai hướng, validator bắt | G3 (collision-free 20 seed) + `lifelong_validation.py` bắt được; rà khối "goal-table swap" §4.3 |
| R3 | Core tv1 throw do validation chặt (pos trùng/blocked) | exception lúc runtime | starts tv3 đã được `main.cpp` validate (distinct, trong ô `e`); DistTable INF không throw |
| R4 | Hiệu năng: `PibtSolverStep` cấp phát O(num_cells)/bước | wall_ms tăng nhẹ | tv3 cũ cũng cấp phát tương tự; pilot đo wall_ms so ~180ms cũ — warehouse nhỏ, không đáng ngại |
| R5 | tv2 bị ảnh hưởng ngoài ý muốn | G2 fail | Dừng ngay (nguyên tắc §3 bị phá) — đây là lý do tồn tại G2 |
| R6 | Quên reconfigure CMake sau khi tv3 link tv1_core | link error | Bước 3 đã ghi rõ: `cmake -S ... -B ...` rồi mới build |

**Thoát hiểm tổng:** nếu G4 fail kéo dài (tp < 0.90 sau debug) → `git revert` commit bước 3, tv3 quay về stepper cục bộ (giữ nguyên như `d80ef88`); phần thêm ở tv1 vô hại, giữ lại được. Không có kịch bản nào bắt tv2 phải đổi code.

---

## 9. Ước lượng & phụ thuộc

```
Bước 1 (Hinh) ──► Bước 2 (gate, 15p) ──► Bước 3 (Hòa) ──► Bước 4 ──► Bước 5
   tv1: 2–3h                                 tv3: 3–4h      30p       1–1.5h
        (docs §7 + fix metric có thể Hòa làm song song với bước 3)
Tổng ~7–9h chia 2 người. Sau đó mới chạy exp4 đầy đủ (150 lượt) + E1–E3.
```

**Checklist họp (15 phút):**

- ☐ Câu hỏi mở #4: chốt "tv3 dùng core tv1 (A1)" — đồng ý cả nhóm?
- ☐ Phân công: Hinh = bước 1; Hòa = bước 3–5; bước 2 ai chạy?
- ☐ D09/D10: đóng theo §7 (dùng chung DistTableCache; mechanism/policy)?
- ☐ D17/D20: đồng ý `denom = max_timestep` cho throughput external? `smoke task_num` có đổi thành 500?
- ☐ Git identity từng thành viên (mục 6) — cấu hình trước bước 1
- ☐ Push local `main` (đang ahead 6) lên remote: khi nào, ai push?
- ☐ Sau merge: lịch chạy exp4 đầy đủ + E1–E3
