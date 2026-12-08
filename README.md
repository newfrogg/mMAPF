# MMAPF — BTL Topic 10: Large-Scale MAPF (PIBT, LaCAM, Lifelong MAPF)

> Đề tài 10 môn GTNC (CO5127/CO5115) — *"MAPF quy mô lớn: PIBT, LaCAM\* và Lifelong MAPF"*, mức **Khó**.
> Mục tiêu: **tự cài đặt lõi thuật toán** (không được dùng mã gốc của tác giả làm lõi), đối chiếu với bản gốc trong `external/`, thực nghiệm chuẩn đề bài, chứng minh tính chất lý thuyết.

### Phạm vi đã chốt

| Hạng mục | Quyết định |
|---|---|
| Nhóm | 3 thành viên (`tv1`, `tv2`, `tv3`) — kế hoạch chung tại [PLAN.md](PLAN.md), chi tiết từng thành viên trong `src/tv1/`, `src/tv2/`, `src/tv3/`. |
| Tự cài | PIBT, LaCAM (bắt buộc); Lifelong MAPD (bonus). C++17 |
| Phạm vi ngoài nội dung tìm hiểu riêng | Không tự cài LaCAM\*; dùng LaCAM3 tham chiếu để khảo sát anytime. Không nghiên cứu LNS/LNS2 độc lập; vẫn giữ các cơ chế refiner khi mô tả LaCAM3. |
| Thí nghiệm | E1 mở rộng quy mô, E2 ablation + độ nhạy, E3 optimality gap; ≈ 1.800 lượt bắt buộc (kế hoạch, cập nhật sau khi chạy) |
| Timeout / seed | 10 giây/lượt; 30 seed cho thuật toán ngẫu nhiên |

Chi tiết: [BENCHMARK.md](BENCHMARK.md) (thí nghiệm) và [METRICS.md](METRICS.md) (thước đo).

---

## 1. Giới thiệu vấn đề & Phát biểu bài toán (MAPF)

### 1.1. Bối cảnh thực tế — Từ 1 robot tới 1.000 robot trên sàn kho

- Trong kho hàng tự động khổng lồ như **Amazon** (khởi đầu từ thương vụ 775 triệu USD mua công ty Kiva Systems năm 2012 [[TechCrunch]](https://techcrunch.com/2012/03/19/amazon-scoops-up-kiva-systems-for-775-million/), tới tháng 10/2023 đã triển khai hơn **750.000 robot di động** [[Amazon News]](https://www.aboutamazon.com/news/operations/discover-amazon-technologies)), hay trên đường băng sân bay và mạng đường sắt, hàng trăm phương tiện phải chạy đồng thời trên những lối đi chật hẹp.
- Tìm đường cho **1 robot** rất dễ (giống mở Google Maps), nhưng với **100–1.000 robot** cùng chạy, đường ngắn nhất của xe này lại chắn ngang xe kia — chỉ cần hai xe đấu đầu trong lối đi 1 làn là cả dây chuyền tắc cứng.
- **MAPF (*Multi-Agent Path Finding*)** là bài toán lập lịch từng bước cho cả đội robot từ điểm xuất phát tới đúng đích sao cho **không ai va chạm ai** và **tổng quãng đường / thời gian hoàn thành nhỏ nhất**.

---

### 1.2. Phát biểu bài toán trên lưới ô vuông

Coi mặt sàn kho là một bảng ô vuông tọa độ `(x, y)` (`x`: số cột từ trái sang phải, `y`: số hàng từ trên xuống dưới):

1. **Bản đồ & Robot:** Lưới gồm ô trống đi được (`.`) và ô kệ hàng/tường bị chặn (`█`); có $N$ robot đánh số `1..N`, mỗi robot $i$ xuất phát ở ô $s_i$ và cần về ô đích $g_i$ riêng.
2. **Chuyển động theo nhịp (`t = 0, 1, 2, ...`):** Mỗi nhịp đồng hồ, mọi robot đồng loạt chọn **lên / xuống / trái / phải** sang ô kề hoặc **đứng yên** (cấm đi chéo, cấm nhảy qua đầu nhau, cấm bước vào `█`).
3. **Hai luật cấm va chạm bắt buộc (chuẩn Stern et al., 2019):**
   - **Cấm trùng ô (*Vertex conflict*):** Cùng một nhịp $t$, không có 2 robot nào cùng đứng trên 1 ô.
   - **Cấm đâm trực diện (*Edge / Swapping conflict*):** Trong cùng 1 nhịp, hai robot không được đổi chỗ trực tiếp cho nhau qua cạnh nối 2 ô kề nhau *(nhưng đi nối đuôi vào ô bạn vừa rời ngay trong nhịp đó là hợp lệ)*.
4. **One-Shot MAPF vs Lifelong MAPD:** Trong bài toán chuẩn (**One-Shot**), cả đội về đúng đích rồi dừng hẳn. Trong kho vận hành liên tục (**Lifelong MAPD**), robot vừa giao xong một kiện lại nhận ngay đơn lấy-trả mới không ngừng nghỉ.

---

### 1.3. Ví dụ trực quan `5×5` (5 robot) — Hiểu bài toán và đọc đúng mọi thước đo

Xét một góc kho nhỏ kích thước **`5×5`** có **4 cụm kệ hàng** (`█`) chừa đúng 1 lối xuyên dọc ở cột `2`, 1 hành lang ngang ở hàng `2` và hai hành lang biên trên/dưới:

```text
cột x:   0   1   2   3   4
       ┌───┬───┬───┬───┬───┐
hàng 0 │ . │ 5 │ . │ . │ . │   • Robot 1: (0,2) → (3,2)  | đi 1 mình hết 3 bước
       ├───┼───┼───┼───┼───┤
hàng 1 │ █ │ █ │ 3 │ █ │ █ │   • Robot 2: (4,2) → (1,2)  | đi 1 mình hết 3 bước
       ├───┼───┼───┼───┼───┤
hàng 2 │ 1 │ . │ . │ . │ 2 │   • Robot 3: (2,1) → (2,4)  | đi 1 mình hết 3 bước
       ├───┼───┼───┼───┼───┤
hàng 3 │ █ │ █ │ 4 │ █ │ █ │   • Robot 4: (2,3) → (2,0)  | đi 1 mình hết 3 bước
       ├───┼───┼───┼───┼───┤
hàng 4 │ . │ . │ . │ . │ . │   • Robot 5: (1,0) → (2,2)  | đi 1 mình hết 3 bước
       └───┴───┴───┴───┴───┘
                               ⇒ Cộng lý tưởng khi sàn vắng: LB = 3 + 3 + 3 + 3 + 3 = 15 bước
```

- **Tại sao góc kho nhỏ này lại khó?** `1` và `2` đấu đầu nhau trên trục ngang `(2,2)`, `3` và `4` đấu đầu nhau trên trục dọc qua đúng `(2,2)`, còn `5` lại muốn **đậu ngay tại chính ngã tư `(2,2)`** — chỉ cần đi thiếu phối hợp một nhịp là cả hai trục kẹt cứng.
- **Phương án A (cách phối hợp khéo nhất — `8` nhịp, không va chạm):**

```text
t = 0       t = 1       t = 2       t = 3       t = 4
. 5 . . .   . 5 . . .   5 . 3 . .   5 3 4 . .   . 5 3 4 .
█ █ 3 █ █   █ █ 3 █ █   █ █ 4 █ █   █ █ . █ █   █ █ . █ █
1 . . . 2   . 1 4 2 .   . . 1 2 .   . . 2 . .   . 2 1 . .
█ █ 4 █ █   █ █ . █ █   █ █ . █ █   █ █ 1 █ █   █ █ . █ █
. . . . .   . . . . .   . . . . .   . . . . .   . . . . .

t = 5       t = 6       t = 7       t = 8
. . 5 4 .   . . 4 . .   . . 4 . .   . . 4 . .
█ █ 3 █ █   █ █ 5 █ █   █ █ . █ █   █ █ . █ █
. 2 . 1 .   . 2 3 1 .   . 2 5 1 .   . 2 5 1 .
█ █ . █ █   █ █ . █ █   █ █ 3 █ █   █ █ . █ █
. . . . .   . . . . .   . . . . .   . . 3 . .
```

- **Diễn biến dễ hiểu:**
  - `t=0→3`: `5` lùi vào góc `(0,0)`, `3` lùi lên `(1,0)` nhường đường dọc cho `4` đi thẳng lên đích `(2,0)`; ở hàng `2`, `1` nép tạm xuống ô `(2,3)` để `2` vượt qua `(2,2)` *(ở `t=1→2` và `t=2→3`, `1` rồi `2` lần lượt **đi nối đuôi hợp lệ** vào ô `(2,2)` ngay khi bạn trước vừa rời đi)*.
  - `t=4→6`: Dù **`4` đã chạm đích `(2,0)` tại `t=3`**, nó vẫn bước tạm sang `(3,0)` ở `t=4, 5` để `3` và `5` chui xuống lối dọc, rồi `t=6` mới quay lại đậu hẳn ở `(2,0)`.
  - `t=7→8`: Từng xe lần lượt yên vị tại đích ở các nhịp $c = [5, 4, 8, 6, 7]$.

#### Đọc hiểu toàn bộ thước đo ([METRICS.md](METRICS.md)) không cần biết trước về tối ưu hay lập kế hoạch

Hãy tưởng tượng có 3 cách chỉ đường cho 5 robot trên chính bản đồ `5×5` ở trên:
- **Phương án A (đi khéo nhất):** cả đội đứng yên hẳn ở nhịp $c = [5, 4, 8, 6, 7]$ $\rightarrow$ tổng **30 bước**, nhịp cuối cùng xong việc là **8**.
- **Phương án B (hơi vụng hơn một chút):** ở `t=4..7`, Robot `2` đã về tới đích `(1,2)` ở `t=4`, đứng nghỉ tại đích ở `t=5`, tới `t=6` phải bước tạm ra `(0,2)` nhường lối rồi `t=7` mới vào lại đích ($c = [5, 7, 5, 8, 7]$) $\rightarrow$ tổng **32 bước**, xong ở **nhịp 8**.
- **Phương án C (mạnh ai nấy né tự phát):** gặp nhau lại lùi bước đẩy nhau lòng vòng quanh hành lang $\rightarrow$ tổng **118 bước**, tận **nhịp 34** cả đội mới dừng hẳn.

Từ 3 phương án rất trực quan đó, ta hiểu ngay **5 nhóm thước đo** dùng để chấm bài trong dự án:

1. **Có giải xong kịp giờ và đúng luật không? (`solved`, `Success Rate`, `validated`)**
   - **`solved`:** Giống bài thi bấm giờ tối đa **10 giây**. Tìm ra lịch trình hợp lệ kịp giờ thì được điểm `1`, quá giờ hoặc kẹt cứng là `0`.
   - **`Success Rate — SR (%)`:** Nếu cách đi có khâu "tung đồng xu" chọn hướng ngẫu nhiên khi hai ngả bằng nhau, một lần hên xui chưa nói lên điều gì. Ta phải thử **30 lần** (`30 seed`) và tính tỷ lệ % số lần giải được ($\text{SR} = \frac{100}{30}\sum \text{solved}$). Lần nào quá 10 giây làm tụt `SR` nhưng **bị loại ra khỏi phép đo thời gian trung vị** bên dưới.
   - **`validated` (Trọng tài độc lập chấm lại):** Không tin lời tự báo "tôi xong rồi". Một bộ chấm độc lập sẽ soi lại từng bước đi qua đủ **5 luật**: *(1)* không bước vào kệ hay ra ngoài bản đồ, *(2)* mỗi nhịp chỉ tiến/lùi/lên/xuống 1 ô hoặc đứng yên, *(3)* không đứng trùng ô nhau, *(4)* không đi xuyên qua nhau, *(5)* cuối cùng cả 5 robot đều đứng đúng đích.

2. **Cách đi tốn bao nhiêu bước và mất bao lâu? (`LB`, `SoC`, `Makespan`, `Suboptimality`, `Optimality Gap`)**

   | Phương án trên bài `5×5` | $\text{LB}$ (mơ ước) | $\text{SoC}$ (tổng bước) | $\text{Makespan}$ (nhịp xong) | $\text{Suboptimality}$ ($\text{SoC}/\text{LB}$) | $\text{Gap}$ so với Phương án A |
   |---|---|---|---|---|---|
   | **Phương án A** (khéo nhất — mốc chuẩn) | 15 | **30** | **8** | **2,00** | **0%** |
   | **Phương án B** (vụng hơn 1 chút) | 15 | **32** | **8** | **2,13** | **`+6,67%`** |
   | **Phương án C** (tự phát né nhau) | 15 | **118** | **34** | **7,87** | **`+293,33%`** |

   - **$\text{LB}$ (*Lower Bound* — Mốc mơ ước khi sàn trống không):** Cộng đường ngắn nhất nếu mỗi robot được "bao trọn cả sàn" không ai cản: $3 \times 5 = \mathbf{15}$ bước.
   - **$\text{SoC}$ (*Sum-of-Costs* — Giống "tổng tiền xăng cả đội"):** Cộng thời điểm **đậu hẳn không nhúc nhích nữa** $c_i$ của tất cả robot, tính cả lúc đứng chờ và đi vòng (Phương án A: $5+4+8+6+7 = \mathbf{30}$ bước).
   - **$\text{Makespan}$ (Giờ tan ca):** Nhịp mà **xe cuối cùng** chạm đích và đứng yên ($\max c_i = \mathbf{8}$ ở Phương án A và B, **34** ở Phương án C).
   - **$\text{Suboptimality} = \text{SoC}/\text{LB}$ (Độ đội chi phí vì đường đông):** Phương án A tốn $30/15 = \mathbf{2{,}00}$ — tức ngay cả cách đi khéo nhất vẫn tốn **gấp đôi** lúc sàn vắng vì 5 xe cùng tranh đúng một ngã tư.
   - **$\text{Optimality Gap}$ (%) (Thua phương án chuẩn tốt nhất bao nhiêu %):** Vì mức $\text{LB} = 15$ không ai đạt nổi, ta lấy Phương án A (`30` bước) làm mốc chuẩn để xem cách khác dài hơn bao nhiêu % theo công thức $\text{Gap} = \frac{\text{SoC} - 30}{30}\times 100\%$: Phương án B dài hơn chuẩn **`+6,67%`**, Phương án C dài hơn tới **`+293,33%`**.

3. **Bẫy đếm bước `SoC` vs `SoL` và kiểu giải "sửa bài dần" (`Anytime`)**
   - Ngoài `SoC`, có chỗ lại chấm bằng **`SoL` (*Sum of Loss*)**: *"Nhịp nào robot đứng yên đúng trên đích của mình thì miễn tính bước đó, ngay cả khi lát sau nó lại phải bước ra nhường đường"*, nên luôn có $\text{SoL} \le \text{SoC}$.
   - Nhìn ngay 4 khung hình `t=4..7` của **Phương án B** để thấy sự chênh lệch này:
     ```text
     t = 4       t = 5       t = 6       t = 7
     . . . . .   . . . . .   . . . . .   . . . . .
     █ █ 5 █ █   █ █ . █ █   █ █ . █ █   █ █ 4 █ █
     . 2 1 . .   . 2 5 1 .   2 5 4 1 .   . 2 5 1 .   ← Robot 2 tới đích (1,2) ở t=4, đứng nghỉ ở t=5,
     █ █ . █ █   █ █ 4 █ █   █ █ . █ █   █ █ . █ █     bước ra (0,2) ở t=6 nhường đường, t=7 quay lại!
     . 3 4 . .   . . 3 . .   . . 3 . .   . . 3 . .
     ```
     Ở nhịp `t=4→5`, Robot `2` đứng im trên đúng đích `(1,2)` nên **`SoL` miễn tính 1 bước này**, dù ở `t=6` nó lại phải bước ra `(0,2)` rồi `t=7` mới đậu hẳn. Vì thế **cùng một lịch trình của Phương án B nhưng `SoL = 31` còn `SoC = 32`**.
   - **Bẫy với đường `Anytime`:** Kiểu giải "sửa bài dần" giống lúc đi thi — lập tức chép ra một bản nháp hợp lệ để chắc chắn có bài nộp, rồi dùng thời gian còn lại gọt sửa cho đường đi ngắn dần (chẳng hạn giảm từ `31` xuống `30`). **Cạm bẫy nằm ở chỗ:** bảng theo dõi quá trình sửa bài thường ghi điểm theo **`SoL`**, còn con số chốt hạ cuối cùng lại tính theo **`SoC`** — **tuyệt đối không so chéo hai thang điểm khác nhau này**.

4. **Đo thời gian máy suy nghĩ và thống kê công bằng (`Runtime`, `Số trạng thái`, `Log–log α, R²`, `Median ± IQR`, `Mann–Whitney U`)**
   - **Nhiều chiếc đồng hồ đo thời gian:** Phải phân biệt rõ thời gian chuẩn bị đọc bản đồ, thời gian tìm ra bản nháp đầu tiên (**`initial_runtime_ms`**), tổng thời gian thực hiện (**`runtime_ms`** — riêng với kiểu "sửa bài dần" luôn tận dụng hết trọn **10 giây** cho phép nên **cấm lấy con số 10 giây này để chê nó chậm hơn cách khác**), và tổng thời gian chờ thực tế kể cả mở file (`wall_ms`). Ngoài ra, đồng hồ đếm theo số nguyên mili-giây sẽ làm tròn các bài nhỏ `< 1 ms` về **`0 ms`**, nên mã nguồn tự cài cần đo bằng số thực thập phân.
   - **Đếm số phương án/trạng thái đã thử:** Đo "công sức vắt óc" của chương trình để so sánh công bằng dù chạy trên máy tính mạnh hay yếu.
   - **Tốc độ phình thời gian (`Log–log α, R²`):** Kiểm tra xem khi **gấp đôi số robot** thì thời gian máy suy nghĩ tăng lên mấy lần ($T \propto N^\alpha$): $\alpha \approx 1$ là tăng gấp đôi, $\alpha = 2$ là tăng gấp 4 lần; $R^2$ càng gần `1` thì xu hướng càng đều đặn. Trong công thức có gài sẵn **sàn `0,5 ms`** để những bài quá nhỏ bị làm tròn `0 ms` (như bài `5×5` này) không gây lỗi $\log(0)$.
   - **Trung vị (`Median ± IQR`) và `Mann–Whitney U` ($p < 0{,}05$):** Giả sử chạy 30 lần có 29 lần mất `10 ms` và duy nhất 1 lần máy bị khựng mất `5.000 ms` — nếu lấy trung bình cộng (`Mean`) thì kết quả bị kéo vọt lên `176 ms`, còn lấy số đứng giữa (**`Median`**) thì vẫn giữ đúng `10 ms` (kèm `IQR` cho biết độ ổn định). Khi muốn chốt hai cách làm thực sự hơn kém nhau hay chỉ do hên xui, ta dùng kiểm định hạng **`Mann–Whitney U`** với ngưỡng **`p < 0,05`**.

5. **Khi kho hàng chạy liên tục suốt ngày đêm (`Lifelong MAPD`)**
   - Thay vì giao 1 đợt rồi nghỉ, robot vừa trả hàng xong lại nhận đơn mới liên tục. Khi đó ta chấm bằng **`Throughput`** (trung bình mỗi nhịp cả kho giao xong bao nhiêu đơn hàng) và **`Service time`** (mỗi đơn hàng từ lúc đặt tới lúc giao xong phải đợi bao nhiêu **nhịp bước đi trên bàn cờ** — không đánh đồng với thời gian **mili-giây** máy tính chạy).

*(Công thức chi tiết từng đại lượng xem tại [METRICS.md](METRICS.md).)*

---

### 1.4. Tại sao bài toán trở nên cực khó khi tăng lên 1.000 robot?

1. **Hiệu ứng dây chuyền (*15-puzzle* phóng đại):** Khi sàn kho đông đặc, 1 robot muốn nhích chỗ thường buộc hàng chục robot xung quanh phải dịch chuyển dây chuyền theo.
2. **Bùng nổ tổ hợp:** Mỗi nhịp 1 robot có **5 lựa chọn** (4 hướng + đứng yên); tính đồng thời nước đi cho **1.000 robot** chỉ trong **1 nhịp kế tiếp** đã có tới $5^{1000}$ khả năng — lớn gấp bội tổng số nguyên tử trong vũ trụ quan sát được.
3. **Khó về mặt toán học:** Kiểm tra xem *có tồn tại đường đi không* làm nhanh được (Kornhauser et al., 1984), nhưng **tìm đường ngắn nhất tuyệt đối** là bài toán **NP-hard** (Ratner & Warmuth, 1990; Yu & LaValle, 2013) — nên ở quy mô lớn bắt buộc phải đánh đổi giữa tốc độ và độ tối ưu.

---

### 1.5. Bức tranh toàn cảnh 3 hướng giải quyết được đối chiếu trong Đề 10

| Hướng tiếp cận | Ý tưởng cốt lõi | Điểm mạnh & Điểm yếu | Bản gốc (`external/`) |
|---|---|---|---|
| **1. Phản xạ tức thời (`PIBT`)** | Xét từng nhịp theo độ ưu tiên: gặp xe chắn thì tạm **"mượn quyền ưu tiên"** hối xe trước dẹp chỗ, đụng ngõ cụt thì quay lui thử hướng khác. | **Siêu nhanh** (1.000 robot chỉ vài chục ms), nhưng tầm nhìn 1 bước nên đường hay vòng vèo (`SoC` cao) hoặc lặp kẹt (*livelock*) nếu thiếu mẹo hoán đổi (*Swap trick*). | `external/pibt2` (Okumura AIJ 2022) |
| **2. Tìm kiếm cấu hình + Anytime (`LaCAM / LaCAM*`)** | Coi vị trí cả đội ở mỗi nhịp là một "tấm ảnh cấu hình", dùng `PIBT` sinh nhanh tấm ảnh kế và chỉ quay lui đặt ràng buộc khi gặp bế tắc; `LaCAM*` tiếp tục tinh chỉnh tới hết giờ. | Giải **100%** tới 1.000 robot; **`LaCAM*`** cho đường đi sát chuẩn cận tối ưu chỉ sau ~1 giây. | `external/lacam3` (Okumura IJCAI 2023 / AAMAS 2024) |
| **3. Chuẩn có bảo đảm (`EECBS`) & Kho liên tục (`Lifelong MAPD`)** | `EECBS` cho từng xe tìm đường trước rồi rẽ nhánh tách va chạm (nới tối đa hệ số $w$). `Lifelong MAPD` (`PIBT-MAPD` vs `Token Passing`) chuyển sang nhận đơn lấy-trả không ngừng. | `EECBS` giữ chuẩn tối ưu nhưng **tắc khi $N$ lớn** (200–600 robot). Trên kho liên tục, `PIBT-MAPD` cho thông lượng cao hơn và nhanh hơn hàng trăm lần `Token Passing`. | `external/EECBS` (Li et al. AAAI 2021) & `pibt2/mapd` |

---

## 2. Phân công và tích hợp (`tv1`, `tv2`, `tv3`)

> Lõi thuật toán trong `src/tv*/` **tự cài từ paper**; mã gốc trong `external/` chỉ dùng để đối chiếu. Kế hoạch tổng thể: [PLAN.md](PLAN.md).

| Thành viên | Thư mục | Kế hoạch & chi tiết công việc |
|---|---|---|
| **`tv1`** | `src/tv1/` | [src/tv1/PLAN_TV1.md](src/tv1/PLAN_TV1.md) |
| **`tv2`** | `src/tv2/` | [src/tv2/PLAN_TV2.md](src/tv2/PLAN_TV2.md) |
| **`tv3`** | `src/tv3/` | [src/tv3/PLAN_TV3.md](src/tv3/PLAN_TV3.md) |

```text
src/tvX/build/<solver> ──(instance JSON)──▶ benchmarks/compare_with_reference.py (vs external/)
                                        └── benchmarks/run_all.py → analyze_and_plot.py
```

---

## 3. Benchmark & bản đồ cốt lõi

### 3.1. Bộ metric & quy chuẩn bắt buộc

Chi tiết công thức xem tại [METRICS.md](METRICS.md), thiết kế thí nghiệm tại [BENCHMARK.md](BENCHMARK.md).

| # | Metric | Phạm vi đo | Thí nghiệm |
|---|---|---|---|
| 1 | **Success rate** (%) + `validated` | % lượt giải xong **≤ 10 s** và hợp lệ 5 luật (≥ 30 seed) | E1, E2 |
| 2 | **Runtime** (ms) | Median ± IQR; tách riêng thời gian khởi tạo | E1, E2, E3 |
| 3 | **SoC, Makespan, SoC / LB** | `LB` = tổng đường ngắn nhất đơn lẻ; `SoC` = tổng bước cả đội | E1, E2, E3 |
| 4 | **Đường anytime** | Quá trình cải thiện theo thời gian của LaCAM\* (`external/lacam3`) | E1, E2 |
| 5 | **Optimality gap** (%) | So với EECBS: w = 1.2 (E1, E2), w = 1.0 (E3) | E1, E2, E3 |
| 6 | **Log–log α, R²** | Bậc mở rộng thời gian theo số robot $N$ | E1 |
| 7 | **Mann–Whitney U** ($p$), **Peak RSS** | Kiểm định hai phía $\alpha = 0{,}05$ cho mọi kết luận; kèm phần cứng | E2, mọi lượt |
| 8 | **Throughput, Service time** | **Bonus +1** — Lifelong MAPD trên `warehouse.map` | Bonus |

**Quy chuẩn bắt buộc:** ≥ 2 bản đồ; quy mô E1 $N \in \{100, 200, 400, 600, 800, 1000\}$; ≥ 30 seed/instance; chỉnh tham số trên `random-2`, báo cáo trên `random-1`; kết luận *"A tốt hơn B"* chỉ hợp lệ khi Mann–Whitney $p < 0{,}05$ (tính sẵn trong `benchmarks/analyze_and_plot.py`).

### 3.2. Bộ bản đồ benchmark (`data/sample/`)

Mọi bản đồ đều có **1 thành phần liên thông** (chi tiết cấu trúc hình học, định dạng file và ví dụ minh họa xem tại [BENCHMARK.md §2](BENCHMARK.md#2-dữ-liệu-có-sẵn-biên-giớivật-cản-và-phần-tự-sinh-lúc-chạy)):

| Bản đồ | Kích thước | Ô trống / Cản | Ngõ cụt / Hành lang (`deg 1/2`) | Dải $N$ & `.scen` | $\rho_{\max}$ | Mục đích |
|---|---|---|---|---|---:|---|
| `empty-48-48.map` | `48 × 48` | `2.304` / `0` (`0%`) | `0` / `4` | `exp1`: `100..1.000` (`1.000`) | **`43,40%`** | Đối đầu mật độ cực dày |
| `random-64-64-20.map` | `64 × 64` | `3.270` / `826` (`20,17%`) | `94` / `555` | `exp1`: `100..1.000` (`1.000`) | **`30,58%`** | Quy mô lớn 20% cản (EECBS & PIBT) |
| `random-32-32-20.map` | `32 × 32` | `819` / `205` (`20,02%`) | `20` / `161` | `exp2`: `50..200` (`409`) | **`24,42%`** | Bẫy ngõ cụt (ablation 30 seed) |
| `warehouse.map` (+ `.pd`) | `35 × 21` | `635` / `100` (`13,61%`) | `0` / `9` | `exp4`: `10..50` (MAPD) | **`7,87%`** | Kho 5×2 kệ `T`; 50 điểm đỗ `e` ($N \le 50$) |

* **Bản đồ phụ (test / E3):** `empty-8-8.map` (`8×8`, unit test), `random-32-32-10.map` (`32×32`, `9,96%` cản, `461` cặp `.scen`), `room-64-64-8.map` (`64×64`, `864` cản dạng phòng, `1.000` cặp `.scen`).
* **Định dạng file & quy ước tọa độ** (xem giải thích + ví dụ từng dòng tại [BENCHMARK.md §2.2](BENCHMARK.md#22-giải-phẫu-chi-tiết-3-loại-file-dữ-liệu-map-scen-pd-kèm-ví-dụ-thực-tế)): dùng chuẩn lưới `.map` (`(x, y) = (cột, hàng)`, riêng `EECBS` dùng `(hàng, cột)`), đề thi `.scen` (9 cột tab) cho One-Shot, và bản đồ phân vai `.pd` cho kho liên tục (`warehouse.map.pd`).
* **Cơ chế cấp phát nguồn–đích (`starts`, `goals`) & `seed`** (xem bảng đối chiếu tại [BENCHMARK.md §2.1](BENCHMARK.md#21-cơ-chế-cấp-phát-nguồnđích-startsgoals-và-vai-trò-của-seed)): **One-Shot (`E1–E3`)** cắt cố định $N$ dòng đầu từ `.scen` (`seed` chỉ phá hòa trong thuật toán); **Lifelong (`Bonus`)** random `starts` từ `50` bãi đỗ `e` và luồng đơn hàng từ `302` quầy `s` trong `.pd` theo `seed`.

---

## 4. Cấu trúc thư mục

```text
MMAPF/
├── README.md, PLAN.md, METRICS.md, BENCHMARK.md
├── requirements.txt                # numpy, pandas, matplotlib, scipy, pyyaml
├── src/
│   ├── tv1/                        # Thành viên 1 — chi tiết trong src/tv1/PLAN_TV1.md
│   ├── tv2/                        # Thành viên 2 — chi tiết trong src/tv2/PLAN_TV2.md
│   └── tv3/                        # Thành viên 3 — chi tiết trong src/tv3/PLAN_TV3.md
├── benchmarks/
│   ├── config.yaml                 # solver, bản đồ, seeds (30), agent counts
│   ├── run_all.py                  # chạy external/ + adapter JSON & chuẩn hóa CSV/JSON
│   ├── compare_with_reference.py   # so sánh A/B solver tự cài vs bản gốc (mục 5)
│   ├── ours_stub_solver.py         # template solver theo JSON contract
│   ├── analyze_and_plot.py         # median±IQR, log–log α, gap, Mann–Whitney, plot
│   └── results/                    # summary.csv, report_metrics.md, compare/, archive_probe_1s/
├── data/sample/                    # MovingAI maps & scenarios (random-1 / random-2)
└── external/                       # Git submodules bản gốc (pibt2, lacam3, EECBS — chỉ đối chiếu)
```

---

## 5. Script đối chiếu bản gốc (`benchmarks/compare_with_reference.py`)

Chạy cùng 1 instance qua 2 solver, tự **validate 5 luật độc lập**, tính `LB` (BFS), xuất `SR`, `runtime`, `SoC/LB`, `gap (%)` và `Mann–Whitney p` vào `benchmarks/results/compare/<ours>_vs_<ref>_<map>.{md,json}` (`PASS`: SR=100% bằng nhau; `WARN`: lệch ≤ 10 điểm %; `FAIL`: lệch > 10 điểm % hoặc self-check sai).

```bash
# 1. Self-check pipeline (trả gap=0%, p=1.0 -> PASS)
python3 benchmarks/compare_with_reference.py \
  --ref pibt2_pibt --ours pibt2_pibt --map random-32-32-10 --ns 10 --seeds 1,2,3 --time-limit 1 --selfcheck

# 2. Cross-reference A/B (so 2 solver gốc)
python3 benchmarks/compare_with_reference.py \
  --ref eecbs --ours lacam3_lacam_swap --map random-32-32-20 --ns 20,30 --seeds 1,2,3 --time-limit 2

# 3. Adapter cho binary tự cài (src/tv*/build/<solver>; template I/O: benchmarks/ours_stub_solver.py)
python3 benchmarks/compare_with_reference.py \
  --ref pibt2_pibt --ours-cmd "src/tv1/build/pibt {instance}" --ours-name tv1_pibt \
  --map random-32-32-10 --ns 10,20 --seeds 1,2,3 --time-limit 1
```

**JSON Contract (`{instance}` → stdout):**
- **One-Shot Input:** `{"map", "width", "height", "grid", "starts": [[x,y],...], "goals": [[x,y],...], "seed", "time_limit_sec", "max_timestep"}` *(tọa độ `(col, row)`).*
- **Lifelong Input (`run_lifelong_json_command`):** `{"map", "width", "height", "grid", "pickup_locations": [[x,y],...], "parking_locations": [[x,y],...], "num_agents", "seed", "task_frequency", "task_num", "max_timestep", "time_limit_sec"}` *(đọc `s`/`e` từ `.pd` qua `run_all.py:parse_mapd_locations`).*
- **Output:** `{"solved": true, "runtime_ms": 12.3, "sum_of_costs": 456, "makespan": 12, "trajectory": [[[x,y],...], ...]}` *(t=0 bằng `starts`; `sum_of_costs`/`makespan` có thể bỏ qua vì script tự tính lại và validate).*

---

## 6. Build các repo đối chiếu trong `external/`

> Clone đủ submodule: `git clone --recursive <url>` (hoặc `git submodule update --init --recursive`). Build tối đa `-j2`, chạy tuần tự (`max_workers: 1`) do giới hạn RAM 8 GB.

- **`external/pibt2`** (GCC 13 cần ép `<cstring>/<cstdint>`, CMake 4 cần `CMAKE_POLICY_VERSION_MINIMUM=3.5`):
  ```bash
  cmake -B external/pibt2/build -S external/pibt2 \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -DCMAKE_CXX_FLAGS="-include cstring -include cstdint"
  cmake --build external/pibt2/build -j2 --target mapf mapd
  ```
- **`external/lacam3`**:
  ```bash
  cmake -B external/lacam3/build -S external/lacam3 -DCMAKE_POLICY_VERSION_MINIMUM=3.5
  cmake --build external/lacam3/build -j2 --target main
  ```
- **`external/EECBS`** (cần `libboost-all-dev`; lưu ý CLI dùng `(row, col)` — `run_all.py` tự quy đổi):
  ```bash
  cmake -B external/EECBS/build -S external/EECBS -DCMAKE_BUILD_TYPE=Release
  cmake --build external/EECBS/build -j2
  ```

---

## 7. Chạy bộ Benchmark

```bash
# Smoke test nhanh
python3 benchmarks/run_all.py --smoke && python3 benchmarks/analyze_and_plot.py

# Full benchmark (theo benchmarks/config.yaml)
python3 benchmarks/run_all.py --exp all && python3 benchmarks/analyze_and_plot.py
```

## 8. TV3 implementation and verified bonus runs

TV3's C++17 lifelong solver and shared statistics are implemented, using TV1's
shared PIBT core via `pibt_step_ordered` (A1, `merge.md`). Build, test, and JSON
event semantics are documented in [src/tv3/README.md](src/tv3/README.md).
The warehouse evaluation completed **150/150 validated runs**: 50 own, 50 external
PIBT-MAPD, and 50 Token Passing, each over 500 steps. Results are isolated from
historical experiments in [the TV3 report](benchmarks/results/tv3/report_metrics.md)
and [summary.csv](benchmarks/results/tv3/summary.csv). E1–E3 have not been rerun.
