# BENCHMARK.md — Kế hoạch Thí nghiệm (Đề 10)

> Bộ thí nghiệm gồm **3 thí nghiệm bắt buộc (E1–E3) + 1 phần bonus Lifelong MAPD**, tổng **≈ 1.818 lượt bắt buộc** (mỗi lượt chạy = 1 thuật toán × 1 bản đồ × 1 mức số robot $N$ × 1 `seed`). Định nghĩa và công thức của các thước đo xem tại [METRICS.md](METRICS.md).

---

## 1. Phạm vi & quy chuẩn thực nghiệm (Mục 3.3)

| Tham số | Quy chuẩn đã chốt |
|---|---|
| Solver tự cài / Phạm vi | Tự cài lõi **C++17** (`tv1`, `tv2`, bonus `tv3`); dùng LaCAM\* từ `external/lacam3` để đo anytime. Không có nội dung nghiên cứu LNS/LNS2 độc lập; giữ các mô tả refiner gắn với LaCAM3. |
| Đối chiếu `external/` | `external/pibt2`, `external/lacam3`, `external/EECBS`. |
| Timeout & Seed | **10 s/lượt** (quá giờ = thất bại, không tính vào median thời gian chạy); `seed` cố định, thuật toán ngẫu nhiên chạy **≥ 30 seed/instance**. |
| Tập chỉnh vs báo cáo | Chỉnh tham số trên tập `*-random-2.scen`; **chỉ báo cáo** số liệu trên tập `*-random-1.scen`. |
| Thống kê & Phần cứng | **Median ± IQR**; kiểm định **Mann–Whitney U** hai phía ($\alpha = 0{,}05$); ghi cấu hình CPU, RAM (8 GB, chạy tuần tự `max_workers: 1`), **Peak RSS (MB)**. |

---

## 2. Dữ liệu có sẵn, biên giới/vật cản và phần tự sinh lúc chạy

Để tránh nhầm lẫn *"cái gì đã vẽ sẵn trong file, cái gì tool tự bốc ngẫu nhiên khi bấm chạy"*, toàn bộ đầu vào của thí nghiệm được chia làm **3 phần rõ rệt**:

### 1) Những thứ CÓ SẴN cố định trên ổ cứng (`data/sample/`)

- **Bản đồ địa hình (`.map`):** Giống bản vẽ mặt bằng sàn kho chia thành lưới ô vuông — `.` là ô trống robot đi được, `@` (hoặc `T`) là tường/kệ hàng chắn đường.
- **Bản đồ phân khu kho hàng (`.pd` — chỉ dùng cho phần Bonus):** Đi kèm `warehouse.map`, đánh dấu sẵn vai trò từng ô: `302` ô **quầy lấy/trả hàng** (`s`), `50` ô **bãi đỗ chờ** (`e`), `283` ô hành lang (`.`) và `100` ô kệ (`T`).
- **Kịch bản đề thi (`.scen`):** Giống một "tập đề bài" đã lập sẵn 409–1.000 dòng; mỗi dòng ghi sẵn tọa độ xuất phát và đích của riêng 1 robot. Mọi bản đồ đều có **1 thành phần liên thông** (không có vùng bị cô lập).

| Bản đồ | Kích thước | Ô trống / Cản | Ngõ cụt (`deg 1`) / Hành lang (`deg 2`) | Dùng cho | Số dòng `.scen` (`r1 / r2`) | $\rho_{\max}$ | Đặc điểm chính |
|---|---:|---:|---:|---|---|---:|---|
| `empty-48-48` | `48 × 48` | `2.304` / `0` (`0%`) | `0` / `4` | E1 | `1.000` / `1.000` | **`43,40%`** | Sân trống hoàn toàn — đối đầu mật độ dày nhất ($N=1.000$) |
| `random-64-64-20` | `64 × 64` | `3.270` / `826` (`20,17%`) | `94` / `555` | E1 | `1.000` / `1.000` | **`30,58%`** | Rải ~20% tường cản tạo nhiều nút thắt ở quy mô lớn |
| `random-32-32-20` | `32 × 32` | `819` / `205` (`20,02%`) | `20` / `161` | E2 | `409` / `409` | **`24,42%`** | Sân nhỏ + ~20% tường, ngõ cụt dày — PIBT thuần rất dễ kẹt |
| `random-32-32-10` | `32 × 32` | `922` / `102` (`9,96%`) | `7` / `62` | E3 | `461` / `461` | **`4,34%`** | Lưới thưa ~10% cản dùng đo optimality gap ở $N \le 40$ |
| `room-64-64-8` | `64 × 64` | `3.232` / `864` (`21,09%`) | `14` / `284` | E3 | `1.000` / `1.000` | **`1,24%`** | Chia nhiều phòng nối nhau qua cửa hẹp 1 ô |
| `warehouse.map` | `35 × 21` | `635` / `100` (`13,61%`) | `0` / `9` | Bonus | Dùng `.pd` | **`7,87%`** | Kho 5×2 dãy kệ `T`, `302` quầy `s`, `50` bãi đỗ `e` ($N \le 50$) |

**Giải thích nhanh các cột hình học (dễ hiểu cho mọi người):**
- **Ô ngõ cụt (`deg 1`):** Ô trống có 3 mặt bị tường bịt kín, chỉ còn đúng **1 lối vào/ra duy nhất** (robot chui vào muốn ra phải lùi lại đúng lối cũ).
- **Ô hành lang hẹp 1 làn (`deg 2`):** Ô trống chỉ thông với đúng **2 ô bên cạnh** (2 xe đi ngược chiều gặp nhau ở đây là không thể tự lách qua nhau, 1 xe buộc phải lùi ra chỗ rộng nhường đường).
- **Mật độ tối đa ($\rho_{\max} = N_{\max} / \text{Số ô trống}$):** Ở mức đông robot nhất, các robot đứng chiếm bao nhiêu % diện tích sàn đi được (ví dụ `empty-48-48` có `1.000` robot trên `2.304` ô trống $\implies \rho_{\max} = \mathbf{43{,}40\%}$, tức trung bình cứ hơn 2 ô sàn lại có 1 robot đứng).
- *Ghi chú:* Toàn bộ `.scen` đã được kiểm tra đủ dòng, không trùng điểm xuất phát hay trùng đích, và mọi điểm đều nằm trên ô trống. Bản đồ phụ `empty-8-8.map` (`8×8`, `64` ô trống) chỉ dùng cho unit test.

### 2) Biên giới (`boundary`) và Vật cản (`obstacle`): Cố định 100%, không bao giờ random lúc chạy

- **Khung biên giới (`boundary`):** Cố định đúng theo `width × height` ghi ở đầu mỗi file `.map` (ví dụ `48 × 48`). Robot bước ra ngoài khung này là phạm luật.
- **Vật cản (`obstacle`):** Toàn bộ tường (`@`) và kệ hàng (`T`) được **đọc nguyên xi từ file `.map` có sẵn** — khi chạy thí nghiệm, **tool không bao giờ tự vẽ thêm tường hay thu hẹp biên giới**.
- **Giải thích tên file dễ gây hiểu nhầm (`random-32-32-20.map`, `*-random-1.scen`):** Chữ `"random"` trong tên file chỉ là **tên gốc của bộ chuẩn quốc tế MovingAI** (tác giả bộ chuẩn đã tạo ngẫu nhiên 1 lần từ trước rồi **lưu chết thành file chuẩn** để các bài báo trên thế giới cùng thi chung một đề). Trong kho dữ liệu `data/sample/`, cả bản đồ lẫn file `.scen` đều là **dữ liệu tĩnh 100%** (`*-random-2.scen` dùng để chỉnh tham số; `*-random-1.scen` dùng để đo và báo cáo chính thức).

### 2.1. Cơ chế cấp phát nguồn–đích (`starts`/`goals`) và vai trò của `seed`

*(Phần 3: Tool `run_all.py` nạp cố định cái gì, và sinh ngẫu nhiên cái gì lúc bấm chạy?)*

Khi chạy `python3 benchmarks/run_all.py`, người lập trình (`tv1`, `tv2`, `tv3`) **không tự nghĩ ra đề**. Tùy theo từng loại bài toán, tool giao đề theo 1 trong 2 chế độ:

| Thành phần lúc bấm chạy | Bài toán 1 chuyến — **One-Shot MAPF** (`E1, E2, E3` — `tv1`, `tv2`) | Bài toán kho liên tục — **Lifelong MAPD** (`Bonus` — `tv3` trên `warehouse`) |
|---|---|---|
| **Số lượng robot $N$** | **KHÔNG random** — chạy lần lượt từng mức cố định trong [config.yaml](benchmarks/config.yaml) (`E1`: `100..1.000`; `E2`: `50, 100, 200`; `E3`: `10, 20, 40`). | **KHÔNG random** — chạy lần lượt từng mức cố định `10, 20, 30, 40, 50` ($N \le 50$ để đủ `50` bãi đỗ `e`). |
| **Biên giới & Vật cản** | **Lấy cố định từ `.map`** (`width × height`, tường `@`). | **Lấy cố định từ `.map` + `.pd`** (`100` kệ `T`, `302` quầy `s`, `50` bãi đỗ `e`). |
| **Vị trí nguồn (`starts`, lúc $t=0$)** | **KHÔNG random** — tool [run_all.py](benchmarks/run_all.py) cắt đúng **$N$ dòng đầu** (`start_x, start_y`) trong file `.scen` có sẵn. | **RANDOM lúc chạy (theo `seed`)** — xáo trộn ngẫu nhiên `50` bãi đỗ `e` trong `.pd`, rồi lấy $N$ ô đầu cho $N$ robot đứng chờ. |
| **Vị trí đích (`goals`) / Đơn hàng (`tasks`)** | **KHÔNG random** — tool cắt đúng **$N$ dòng đầu** (`goal_x, goal_y`) trong `.scen`, cố định suốt lượt chạy. | **RANDOM lúc chạy (theo `seed`)** — mỗi nhịp bốc ngẫu nhiên `1` đơn mới (`ô lấy s ≠ ô giao s`) từ `302` quầy `s` (`task_frequency=1.0`, tới đủ `500` đơn). |
| **Vai trò của `seed`** (`1..30` / `1..10`) | Chỉ dùng để "tung đồng xu" **bên trong thuật toán** (`PIBT`, `LaCAM`, `LaCAM*`) khi có nhiều hướng đi tốt ngang nhau. *(`EECBS` không tung đồng xu nên chỉ chạy 1 lượt.)* | Dùng vừa để **random vị trí xuất phát + chuỗi đơn hàng** lúc chạy, vừa dùng cho tung đồng xu nội bộ thuật toán (`PIBT-MAPD`, `TP`, `tv3`). |

**Tóm tắt cho code tự cài (`src/tv1/`, `src/tv2/`, `src/tv3/`):**
- **`tv1`, `tv2` (One-Shot — `run_json_command`):** Tool `run_all.py` đã đọc `.map` + cắt sẵn $N$ dòng đầu `.scen` và ghi thẳng `"width"`, `"height"`, `"grid"`, `"starts"`, `"goals"` vào file `instance.json`. Code C++ của `tv1`, `tv2` **chỉ giải đúng các điểm xuất phát/đích đã giao**, tuyệt đối không tự random lại vị trí; chỉ dùng `"seed"` cho `std::mt19937(seed)` để phá hòa khi chọn nước đi. *(Khi gọi `external/pibt2`, tool cũng khóa `random_problem=0` để dùng đúng đề từ `.scen`.)*
- **`tv3` (Lifelong — `run_lifelong_json_command`):** File `instance.json` **không có sẵn** `"starts"` và `"goals"`, truyền `"map"`, `"width"`, `"height"`, `"grid"`, `"pickup_locations"`, `"parking_locations"`, `"num_agents"`, `"seed"`, `"task_frequency"`, `"task_num"`, `"max_timestep"`, `"time_limit_sec"` (trong đó `pickup_locations`/`parking_locations` được `run_all.py:parse_mapd_locations` đọc sẵn từ `warehouse.map.pd`). Code của `tv3` dùng `"seed"` để random `"starts"` (từ `50` bãi đỗ `e`) và random luồng đơn hàng (từ `302` quầy `s`), rồi in kèm mảng `"starts"` đã chọn ra JSON stdout để tool kiểm tra không đâm tường/đụng nhau (`validate_trajectory(..., goals=None)`).

### 2.2. Giải phẫu chi tiết 3 loại file dữ liệu (`.map`, `.scen`, `.pd`) kèm ví dụ thực tế

Để đọc/viết code chuẩn ngay từ đầu mà không bị lật ngược hàng–cột hay hiểu nhầm dữ liệu, dưới đây là giải thích chi tiết từng dòng bên trong 3 loại file tại `data/sample/`.

#### 2.2.1. File `.map` — Bản đồ địa hình & Quy ước tọa độ `(x, y)`

Mỗi file `.map` (chuẩn MovingAI ASCII Grid) gồm **4 dòng tiêu đề** ở trên cùng *(riêng `warehouse.map` chỉ có **3 dòng** vì bỏ dòng `type octile`)*, theo sau là đúng `height` dòng, mỗi dòng gồm `width` ký tự viết liền nhau:

```text
type octile      ← chuẩn MovingAI (warehouse.map bỏ dòng này)
height 5         ← có 5 hàng ngang (tọa độ y chạy từ 0 đến 4, từ TRÊN xuống DƯỚI)
width 5          ← có 5 cột dọc  (tọa độ x chạy từ 0 đến 4, từ TRÁI sang PHẢI)
map              ← báo hiệu từ dòng sau bắt đầu vẽ lưới bản đồ
.....            ← hàng y = 0: toàn bộ là ô sàn trống ('.', 'G', 'S' = đi được)
.@@.@            ← hàng y = 1: ký tự '@' (hoặc 'T', 'O') là tường/kệ hàng bị CHẶN
.....            ← hàng y = 2
.@.@@            ← hàng y = 3
.....            ← hàng y = 4
```

**Quy ước tọa độ `(x, y)` khi lập trình (cực kỳ dễ nhầm!):**
- Gốc tọa độ `(0, 0)` nằm ở **góc trên bên trái**.
- `x` là **chỉ số cột** (tăng từ trái sang phải: `0 .. width - 1`); `y` là **chỉ số hàng** (tăng từ trên xuống dưới: `0 .. height - 1`). Ví dụ trong hình trên, chữ `@` đầu tiên ở hàng `y = 1`, cột `x = 1` có tọa độ `(1, 1)`.
- Khi lưu bản đồ vào mảng 2 chiều trong C++/Python để biểu diễn đúng từng dòng văn bản vừa đọc, phần tử tương ứng với tọa độ `(x, y)` là **`grid[y][x]`** (hàng `y` trước, cột `x` sau).
- File `.map`, `.scen`, `external/pibt2`, `external/lacam3` và JSON contract của `src/tv*` đều thống nhất dùng **`(x, y) = (cột, hàng)`**. Riêng thư viện đối chiếu **`external/EECBS` dùng ngược lại là `(hàng, cột)`** — script [run_all.py](benchmarks/run_all.py) đã tự động hoán đổi `(r, c) → (c, r)` khi chấm điểm `EECBS`.

#### 2.2.2. File `.scen` — Đề thi cố định cho One-Shot MAPF (`E1, E2, E3`)

Mỗi file `.map` đi kèm với file `.scen` cùng tên (ví dụ `random-32-32-10-random-1.scen`). Dòng đầu luôn ghi `version 1`; mỗi dòng tiếp theo có **9 cột cách nhau bằng phím Tab (`\t`)**, quy định một cặp điểm `(xuất phát → đích)` cho **1 robot**.

Dưới đây là **4 dòng đầu trích nguyên văn** từ [random-32-32-10-random-1.scen](data/sample/random-32-32-10-random-1.scen):

```text
version 1
3	random-32-32-10.map	32	32	11	6	7	18	13.65685425
7	random-32-32-10.map	32	32	29	9	1	16	30.89949493
5	random-32-32-10.map	32	32	9	0	13	21	22.65685425
```

Ý nghĩa cụ thể của **9 cột** trên từng dòng (lấy dòng dữ liệu đầu tiên làm mẫu):

| Thứ tự cột | Giá trị mẫu | Tên / Ý nghĩa dễ hiểu | Tool & code của mình xử lý thế nào? |
|---:|---|---|---|
| Cột 1 | `3` | **Bucket** (nhóm độ dài đường đi của MovingAI) | Bỏ qua (không ảnh hưởng cách giải). |
| Cột 2 | `random-32-32-10.map` | **Tên file bản đồ** đi kèm | Dùng để khớp đúng bản đồ `32 × 32`. |
| Cột 3, 4 | `32`, `32` | **Chiều rộng (`W`) & Chiều cao (`H`)** | Kiểm tra khớp kích thước lưới. |
| **Cột 5, 6** | **`11`, `6`** | **`start_x`, `start_y` — Ô xuất phát của robot** | Robot 1 đứng tại cột `11`, hàng `6`. |
| **Cột 7, 8** | **`7`, `18`** | **`goal_x`, `goal_y` — Ô đích cần tới của robot** | Robot 1 cần về cột `7`, hàng `18`. |
| Cột 9 | `13.65685425` | Độ dài ngắn nhất **có đi chéo** theo chuẩn gốc MovingAI ($\sqrt{2} \approx 1{,}414$) | **Bỏ qua!** Vì đề của ta **cấm đi chéo** (chỉ lên/xuống/trái/phải 4 hướng), script tự tính lại khoảng cách ngắn nhất thực tế `LB` bằng thuật toán **BFS 4 hướng** (riêng Robot 1 cần ít nhất $|11-7| + |6-18| = 16$ bước nếu không vướng tường). |

**Ví dụ cụ thể khi bấm chạy $N = 3$ robot:**
Tool [run_all.py](benchmarks/run_all.py) mở file `.scen`, đọc đúng **3 dòng dữ liệu đầu tiên** và đóng gói thẳng vào `instance.json`:
- Robot 1: xuất phát `[11, 6]` $\to$ đích `[7, 18]`
- Robot 2: xuất phát `[29, 9]` $\to$ đích `[1, 16]`
- Robot 3: xuất phát `[9, 0]` $\to$ đích `[13, 21]`

Tất cả mọi thuật toán (`tv1`, `tv2`, `pibt2`, `lacam3`, `EECBS`) đều nhận **y hệt danh sách 3 cặp điểm này** — hoàn toàn không có chuyện thuật toán này gặp đề dễ, thuật toán kia gặp đề khó.

#### 2.2.3. File `.pd` (`warehouse.map.pd`) — Bản đồ phân vai cho Lifelong MAPD (`Bonus`)

Với bài toán **kho hàng chạy liên tục (`warehouse.map`)**, robot chạy suốt ngày đêm nên **không có file `.scen` định sẵn 1 chuyến đi**. Thay vào đó, bộ dữ liệu cung cấp thêm file [warehouse.map.pd](data/sample/warehouse.map.pd) cùng kích thước `35 cột × 21 hàng = 735 ô` (không có dòng tiêu đề), chồng khít 1-1 lên từng ô của [warehouse.map](data/sample/warehouse.map) để gán vai trò cho từng vị trí:

- `.` (`283` ô): **Hành lang đi lại** — robot chỉ đi ngang qua, không nhận/trả hàng hay đỗ nghỉ lâu ở đây.
- `s` (`302` ô): **Quầy lấy / trả hàng** (*pickup / delivery*) — phân bố dọc sát hai bên các dãy kệ và khu vực rìa kho.
- `e` (`50` ô): **Bãi đỗ chờ** (*non-task endpoints*) — bố trí ở hai khu vực rìa trái (`x = 1..5`) và rìa phải (`x = 29..33`) của kho, là nơi robot xuất phát lúc `t = 0` và quay về nghỉ khi rảnh để không chắn đường xe khác (đảm bảo tính *well-formed* khi $N \le 50$).
- `T` (`100` ô): **Kệ hàng cố định** — tường chắn, robot tuyệt đối không bước vào (`5` hàng × `2` dãy dài `10` ô).

So sánh **5 dòng đầu thực tế (`y = 0..4`)** của `warehouse.map` và `warehouse.map.pd` đặt cạnh nhau:

```text
     [1] warehouse.map (chỉ vẽ đâu là đường '.' và đâu là kệ 'T')
y=0: ...................................
y=1: ...................................
y=2: .......TTTTTTTTTT.TTTTTTTTTT.......
y=3: ...................................
y=4: ...................................

     [2] warehouse.map.pd (phân rõ đâu là hành lang '.', quầy 's', bãi đỗ 'e')
y=0: ...................................
y=1: .ss.es.ssssssssss.ssssssssss.se.ss.
y=2: .se.ss.TTTTTTTTTT.TTTTTTTTTT.ss.ss.
y=3: .ss.ss.ssssssssss.ssssssssss.se.ss.
y=4: .es.se.......................se.se.
```

**Ví dụ từng bước khi bấm chạy `Bonus` với $N = 3$ robot và `seed = 1`:**
1. **Bước 1 — Chọn chỗ đứng đầu ca (`t = 0`):** Solver dùng `seed = 1` để xáo trộn ngẫu nhiên danh sách `50` ô chữ `e` (bãi đỗ chờ) rồi bốc đúng `3` ô đầu làm điểm xuất phát `starts` cho 3 robot. *(Nhờ bốc từ `50` ô `e`, với mọi $N \le 50$ thì cả đội luôn có chỗ đỗ an toàn ngoài hành lang chính.)*
2. **Bước 2 — Sinh luồng đơn hàng liên tục (`t = 0 .. 499`):** Với `task_frequency = 1.0` và `task_num = 500`, mỗi nhịp thời gian bộ sinh ngẫu nhiên theo `seed = 1` lại bốc ngẫu nhiên `1` đơn hàng mới có dạng `(ô lấy hàng p → ô giao hàng d)` sao cho `p` và `d` đều thuộc `302` ô `s` và `p ≠ d`.
3. **Vai trò của `seed`:** Nếu giữ nguyên `N = 3` nhưng đổi từ `seed = 1` sang `seed = 2`, cả `3` bãi đỗ ban đầu lẫn thứ tự `500` đơn hàng được bốc đều thay đổi sang bộ đề ngẫu nhiên mới.

---

## 3. Chi tiết thí nghiệm

### E1 — Mở rộng quy mô (Mục 4.3)
- **Bản đồ:** `empty-48-48`, `random-64-64-20` · **$N \in \{100, 200, 400, 600, 800, 1.000\}$**.
- **Số lượt (`1.092`):** PIBT tự cài (30 seed = 360) + LaCAM tự cài (30 seed = 360) + LaCAM\* external 10 s (30 seed = 360) + EECBS $w=1.2$ (1 seed = 12).
- **Metric:** SR, runtime, SoC/LB, log–log $\alpha$, optimality gap vs EECBS, đường anytime của LaCAM\*.

### E2 — Ablation & độ nhạy tham số (Mục 3.2)
- **Bản đồ:** `random-32-32-20` · **$N \in \{50, 100, 200\}$** · **30 seed**.
- **Ablation PIBT (`180` lượt):** bật vs tắt Swap Trick (2 × 3 × 30) → đo tác động lên SR, SoC và Mann–Whitney $p$.
- **Độ nhạy ngân sách LaCAM\* (`180` lượt):** giới hạn 1 s vs 10 s (2 × 3 × 30) → đo mức cải thiện chất lượng theo thời gian.
- **Tổng E2:** **360 lượt**.

### E3 — Optimality gap trên bài toán nhỏ (Mục 3.2)
- **Bản đồ:** `random-32-32-10`, `room-64-64-8` · **$N \in \{10, 20, 40\}$** · So chuẩn **EECBS $w=1.0$** (`Gap = (SoC_own − SoC_EECBS_w1) / SoC_EECBS_w1 × 100%`).
- **Pilot EECBS $w=1.0$ đã chạy:** `random-32-32-10` ($232 / 474 / 940$, ~1–6 ms); `room-64-64-8` ($472$ ~2 ms, $1.055$ ~18 ms, $2.278$ **`1,28 s`** tại $N=40$).
- **Số lượt dự kiến:** **≈ 366 lượt** (PIBT own + LaCAM own × 30 seed + EECBS $w=1.0$; +~180 nếu thêm LaCAM\* external).
- **Câu hỏi mở:** (1) Giữ $N=40$ trên `room-64-64-8` hay giới hạn $N \le 20$? (2) Thêm LaCAM\* external 10 s vào E3? (3) Mở rộng `empty-8-8`? (4) Báo thêm makespan gap không? (5) So khớp xu hướng own vs external trên cùng bộ E3.

### Bonus — Lifelong MAPD (+1 điểm)
- **Bản đồ:** `warehouse.map`/`.pd`, $T = 500$ bước, `task_frequency = 1.0`, **$N \in \{10, 20, 30, 40, 50\}$**, **10 seed** (`tv3` tự cài: **50 lượt** + đối chiếu **100 lượt** `external/pibt2`: `PIBT-MAPD` vs `Token Passing`).
- **Metric:** Throughput (đơn/bước) và Service time (bước chờ/đơn).

---

## 4. Tổng hợp số lượt & Danh mục solver

| Phần | E1 | E2 | E3 | **Tổng bắt buộc** | Bonus (tự cài + ext) |
|---|---:|---:|---:|---:|---:|
| Số lượt | 1.092 | 360 | ≈ 366 (+~180) | **≈ 1.818** | 50 (+ 100) |

*Thời gian chạy dự kiến **1,5–2 giờ** (chủ yếu do LaCAM\* chạy hết ngân sách 10 s).*

| ID trong `config.yaml` | Vai trò / Nguồn | Thí nghiệm |
|---|---|---|
| `tv1_pibt`, `tv2_lacam`, `tv3_lifelong` | Solver tự cài (`src/tv1..3/`) | E1–E3 / Bonus |
| `pibt2_pibt`, `lacam3_lacam_swap` | Bản gốc (`external/pibt2`, `external/lacam3`) | Đối chiếu |
| `lacam3_lacam_star_t10`, `_t1` | LaCAM\* anytime (`--checkpoints-duration 0.2`) | E1, E2, E3 |
| `eecbs`, `eecbs_w10` | `external/EECBS` (`--suboptimality=1.2` / `1.0`) | E1–E2 / E3 |
| `pibt2_mapd_pibt`, `pibt2_mapd_tp` | `external/pibt2/build/mapd` (`PIBT-MAPD`, `TP`) | Bonus |

---

## 5. Kết quả & Phụ lục thăm dò (1 s)

> **Trạng thái (30/11/2026):** Đã chạy hoàn tất bộ thực nghiệm chính thức **1.968 lượt** (1.818 bắt buộc + 150 bonus Lifelong MAPD; 100% lượt giải được đều hợp lệ qua validator). Kết quả chi tiết, kiểm định Mann–Whitney U và 20 biểu đồ lưu tại [report_metrics.md](benchmarks/results/report_metrics.md), [summary.csv](benchmarks/results/summary.csv) và `benchmarks/results/plots/`; bằng chứng đối chiếu bản gốc, tách tập `random-2` và profiling lưu tại [README_phase2.md](benchmarks/results/compare/README_phase2.md).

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
## 7. TV3 bonus implementation run (2026-11-14)

Executed the planned **50 own + 100 external** warehouse runs (N=10,20,30,40,50;
seeds 1–10; frequency 1; 500 tasks; 500-step horizon; 5-second compute budget).
All **150/150** completed the horizon and passed collision validation. Own runs
also passed independent task-event and metric validation. Aggregate subprocess
wall time was **42.189 s**, excluding build, dependency installation and analysis.
This is a new isolated bonus run; historical E1–E3 data is unchanged.

[Full median/IQR and Mann–Whitney tables](benchmarks/results/tv3/report_metrics.md)
include all three pairwise solver comparisons, peak RSS, and run-time hardware.
Raw trajectories and plots remain local generated artifacts; summary and hardware
metadata are retained. Reproduction commands and interpretation limits are in
[TV3 README](src/tv3/README.md). Equal own/external seeds do not imply identical
starts or task streams; p-values compare independent workload samples (10 seeds
per N, exploratory, without multiple-test correction).
