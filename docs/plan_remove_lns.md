# Kế hoạch cập nhật phạm vi LNS trong báo cáo

## Tóm tắt

Bỏ LNS/LNS2 như một chủ đề nghiên cứu độc lập. Giữ các nhắc đến LNS khi chúng giải thích LaCAM/LaCAM3, chẳng hạn refiner và giới hạn khi diễn giải benchmark. Không sửa mã nguồn bên thứ ba hay chạy lại benchmark.

## Thay đổi dự kiến

- **Chương 1:** bỏ phần giới thiệu LNS như một hướng giải quyết được khảo sát và câu mô tả LNS là nội dung báo cáo; giữ các giải thích cần thiết gắn trực tiếp với LaCAM/LaCAM3.
- **Chương 3:** bỏ ví dụ giải tay LNS2; cập nhật phần dẫn, chú thích bảng quỹ đạo và bảng tổng hợp để chỉ còn các thuật toán thuộc phạm vi.
- **Chương 4:** bỏ phân tích lý thuyết và độ phức tạp riêng của LNS/LNS2; đổi tiêu đề, nội dung bảng và tham chiếu liên quan. Giữ ghi chú refiner LaCAM3 cùng giới hạn diễn giải kết quả.
- **Chương 7:** bỏ LNS/LNS2 khỏi hướng phát triển độc lập; giữ hướng phát triển LaCAM*.
- **Tài liệu dự án:** đồng bộ README, PLAN, BENCHMARK, DISCUSS, `docs/report_outline.md` và `docs/EVALUATION_REPORT.md`. Giữ nguyên câu trích yêu cầu môn học và các nhắc đến LNS gắn với LaCAM.
- **Tài liệu tham khảo:** xóa mục LNS chỉ khi không còn trích dẫn sau khi bỏ nội dung độc lập.
- **Mã nguồn:** không sửa mã nhóm, `external/`, cấu hình hoặc kết quả benchmark. LaCAM3 và refiner tiếp tục được dùng trong vai trò tham chiếu.

## Kiểm tra

- Quét lại để xác nhận không còn phần nghiên cứu, ví dụ hay kế hoạch LNS/LNS2 độc lập; nội dung gắn với LaCAM/LaCAM3 vẫn còn.
- Build lại PDF và rà citation, tham chiếu, bảng.
- Không chạy lại benchmark vì không thay đổi mã hay cấu hình.
