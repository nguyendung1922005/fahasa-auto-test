# Báo cáo lỗi – Sahafa Book Store

Ngày chạy: 08/12/2026 · Công cụ: Selenium 4 + pytest (Python) · Môi trường: Chrome 158 (1366×768) + giả lập Pixel 7 · URL: https://sahafa.dungcan.id.vn

**Kết quả (3 lần chạy liên tiếp, Selenium + pytest):** 82 test tự động · mỗi lần 67 đạt · 14 không đạt · 1 bỏ qua (cần tài khoản test). Cả 3 lần giống hệt nhau; 14 test không đạt đều do các lỗi thật bên dưới.

| ID | Mức độ | Test case | Mô tả lỗi | Kết quả mong đợi | Kết quả thực tế |
|---|---|---|---|---|---|
| BUG-01 | Cao | TC_CART_02 | Bấm **Mua Ngay** khi chưa đăng nhập: hiện alert "Vui lòng đăng nhập để mua sắm!" nhưng **vẫn chuyển sang /checkout** | Ở lại trang sách / mở popup đăng nhập | Vào trang Địa chỉ giao hàng |
| BUG-02 | Cao | TC_CART_04 | Mở thẳng `/checkout` khi chưa đăng nhập vẫn hiển thị form thanh toán | Chuyển hướng đăng nhập | Hiện form "ĐỊA CHỈ GIAO HÀNG" |
| BUG-03 | Cao | TC_API_08, TC_FILTER_01, TC_FILTER_02 | **Lọc theo danh mục hỏng**: `/books?category=fantasy` luôn "Tìm thấy 0 cuốn sách"; API `GET /api/books?category=horror` trả **500 "Lỗi máy chủ"** | Hiện đúng sách của danh mục | 0 kết quả / HTTP 500 |
| BUG-04 | Cao | TC_SEARCH_03 | **Tìm theo tác giả không hoạt động**: tìm "Tolkien" → 0 kết quả (placeholder ghi "Tìm kiếm sách, tác giả, thể loại") | Hiện sách của Tolkien (The Hobbit, The Lord of the Rings…) | "Tìm thấy 0 cuốn sách" |
| BUG-05 | Trung bình | TC_DETAIL_06 | Nút "+" cho tăng số lượng **vượt tồn kho** (sách tồn 9, tăng được tới 13) | Dừng ở số lượng tồn kho | Vượt tồn kho |
| BUG-06 | Trung bình | TC_HOME_11 | Flash Sale ghi **-25%** nhưng giảm thực tế chỉ **20%** (VD: Bạch Dạ Hành 165.000đ / 206.000đ) – 8 sách | Nhãn % khớp giá | Lệch 5% |
| BUG-07 | Trung bình | TC_SEARCH_05 | Không cắt khoảng trắng: tìm "`   hobbit   `" → 0 kết quả | Tìm thấy The Hobbit | 0 kết quả |
| BUG-08 | Thấp | TC_DETAIL_10 | Dữ liệu: sách "Sách hết" (`sach-het`) có **giá 0đ** | Giá > 0 | 0đ |
| BUG-09 | Thấp | TC_NAV_03 | Link "Điều khoản sử dụng", "Chính sách bảo mật" trong popup đăng nhập có `href="#"` (trong khi đã có trang /policy/…) | Trỏ tới trang chính sách | Không đi đâu |
| OBS-01 | Theo dõi | TC_HOME_10 | Thời gian tải trang chủ dao động: 3 lần chạy Selenium đều dưới 5 giây, nhưng ở đợt chạy thử trước (3 luồng song song) có lần 6,2 giây | < 5 giây | Chưa đủ căn cứ để ghi thành lỗi |

### Ghi chú thêm (quan sát, không tính là fail)
- Thẻ sách trong "Top Bán Chạy" có `href` dạng slug (`/books/lord-of-the-rings`) nhưng khi click lại điều hướng theo ID (`/books/17`) – URL không nhất quán.
- Số "Đã bán" của cùng một sách khác nhau giữa các khu vực (VD Men Without Women: Flash Sale 23, Xu hướng 33) và giá trị `sold` của API flash-sale thay đổi giữa các lần tải.
- Tên tác giả trên trang chi tiết tô màu xanh như link nhưng không bấm được.

Bằng chứng cho từng lỗi: mở `kichban_tu_dong/bao_cao/report.html` (ảnh chụp màn hình gắn kèm mỗi ca không đạt; ảnh gốc ở `kichban_tu_dong/bao_cao/anh/`). Kết quả từng lần chạy: `kichban_tu_dong/run_log.md`.
