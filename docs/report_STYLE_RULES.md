# Quy chuẩn trình bày và biên soạn báo cáo LaTeX (`report/`)

Tài liệu này quy định các nguyên tắc thống nhất cho toàn bộ báo cáo (`report/chapters/*.tex`) nhằm đảm bảo văn phong học thuật (literature-first), tính nhất quán giữa các thuật toán và bản biên dịch XeLaTeX sạch cảnh báo.

---

## 1. Văn phong học thuật (Literature-first)

- **Không đưa chi tiết cài đặt vào các chương nội dung chính (Chương 1–7):**
  - Không nhắc đường dẫn tệp nguồn `.cpp`, `.h`, thư mục nội bộ (`src/tv1/`, `src/tv2/`, `src/tv3/`, `external/...`) hoặc tên hàm C++ nội bộ trừ khi thật sự cần thiết để giữ mạch ánh xạ với mã giả.
  - Không dùng tên kiểu dữ liệu C++ STL (`std::shared_ptr`, `std::deque`, `std::stable_sort`, `std::unordered_map`, `std::array`, v.v.); thay bằng khái niệm cấu trúc dữ liệu trừu tượng (*con trỏ chia sẻ*, *hàng đợi hai đầu*, *sắp xếp ổn định*, *bảng băm*, *mảng tĩnh*).
  - Không đưa lời gọi hệ điều hành, cờ dòng lệnh hay khối lệnh shell (`os.killpg`, `/usr/bin/time`, `--no-multi-thread`, `--checkpoints-duration`, `--swap on/off`, v.v.) vào phần nội dung chính. Toàn bộ thông tin ánh xạ mã nguồn và lệnh tái lập thực nghiệm được đặt tập trung tại Phụ lục (`\ref{app:code-layout}` và `\ref{app:repro}`).
- **Giữ nguyên mã định danh solver khớp với chú giải biểu đồ (PNG legends):**
  - Trong các chương thực nghiệm và bảng số liệu, giữ nguyên các định danh khớp với nhãn trên hình vẽ: `tv1_pibt`, `tv1_pibt_swap_off`, `tv2_lacam`, `tv3_lifelong`, `eecbs`, `eecbs_w10`, `lacam3_lacam_star_t10`, `lacam3_lacam_star_t1`, `pibt2_mapd_pibt`, `pibt2_mapd_tp`.
- **Văn phong tiếng Việt học thuật:**
  - Tránh văn phong nháp, ghi chú nội bộ hoặc câu chưa hoàn chỉnh (`\todo{...}` phải được thay thế hoàn toàn).
  - Dùng dấu phẩy thập phân theo chuẩn tiếng Việt trong văn xuôi (`0{,}954`), giữ dấu chấm trong mã định danh hoặc số liệu kỹ thuật khi cần đồng nhất với bảng/biểu đồ.

---

## 2. Nhất quán cấu trúc giữa các giải thuật

- **Thứ tự trình bày cố định:** Mọi mục phân tích, so sánh độ phức tạp và kiểm thử đơn vị phải tuân theo đúng thứ tự:
  $$\text{PIBT} \;\longrightarrow\; \text{LaCAM}^* \;\longrightarrow\; \text{Lifelong MAPD}$$
- **Bộ bảng bắt buộc cho từng giải thuật tự cài:** Mỗi giải thuật (`PIBT`, `LaCAM`, `Lifelong MAPD`) cần có đầy đủ:
  1. Bảng tổng hợp độ phức tạp thời gian và không gian (`tab:complexity-tv1`, `tab:complexity-tv2`, `tab:complexity-tv3`).
  2. Bảng tổng hợp kiểm thử đơn vị (`tab:tv1-unit-tests`, `tab:tv2-unit-tests`, `tab:tv3-unit-tests`).

---

## 3. Quy tắc Float và Bảng (`table`)

- **Vị trí cố định:** Mọi `figure`, `table` và `algorithm` đều dùng tùy chọn `[H]` (từ gói `float`) để tránh trôi hình/bảng sang trang khác.
- **Đóng khung đầy đủ:** Mọi bảng dùng đường kẻ dọc đầy đủ (`|...|`) và đường kẻ ngang `\hline` giữa các hàng tiêu đề và dữ liệu.
- **Căn chỉnh và khoảng đệm:** Dùng cột `m{...}`, `c`, `l`, `r` hoặc cột `Y` (`tabularx`) hợp lý với `\renewcommand{\arraystretch}{1.15}` (hoặc `1.2`) để ô bảng thoáng, không dính chữ vào đường kẻ.
- **Chống tràn lề ngang (`Overfull \hbox`):**
  - Bảng nhiều cột hoặc có chuỗi dài phải bọc trong `\resizebox{\textwidth}{!}{...}`.
  - Tránh đặt chuỗi `\texttt{...}` quá dài không có điểm ngắt dòng trong cột hẹp.
- **Tiêu đề ngắn cho Danh mục bảng/hình (LOT/LOF):**
  - Khi chú thích dài hơn độ rộng dòng của Danh mục bảng (`\listoftables`) hoặc Danh mục hình (`\listoffigures`), bắt buộc dùng `\caption[Tiêu đề ngắn gọn]{Chú thích đầy đủ...}` để tránh cảnh báo `Overfull \hbox` trong `.lot`/`.lof`.

---

## 4. Quy tắc Hình vẽ (`figure`) và Hộp Mã giả (`algorithm`)

- **Cặp hình bản đồ cạnh nhau:** Đặt mỗi hình ở kích thước `0.45\textwidth` để cân đối hai bên và dễ quan sát chi tiết lưới.
- **Sơ đồ rộng (TikZ / kiến trúc / kho hàng):** Thu tỷ lệ bằng `\resizebox{0.92\textwidth}{!}{...}` (hoặc `width=0.92\textwidth` đối với ảnh raster) nhằm giữ khoảng lề an toàn hai bên.
- **Mã giả gọn trên một trang:** Dùng cỡ chữ `\small` hoặc `\footnotesize`, viết câu lệnh súc tích, không lồng quá sâu để mỗi khối `algorithm` nằm trọn trong một trang và không phát sinh cảnh báo `Float too large for page`.

---

## 5. Kiểm tra trước khi hoàn tất

Chạy `cd report && bash build.sh` và kiểm tra `report/build/main.log`:
1. Biên dịch thành công (`exit code 0`), `0` lỗi LaTeX.
2. `0` cảnh báo tham chiếu/nhãn/trích dẫn chưa xác định (`undefined references`, `multiply-defined labels`).
3. `0` cảnh báo `Float too large`.
4. `0` cảnh báo `Overfull \hbox` $\ge 15\text{pt}$ ở toàn bộ các chương, LOT và LOF.
5. Không còn `\todo` trong bất kỳ tệp `.tex` nào được nạp từ `main.tex`.
