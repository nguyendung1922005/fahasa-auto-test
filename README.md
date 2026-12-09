# Kiểm thử tự động – Sahafa Book Store (INT1401 – bài tập lớn)

Hệ thống dưới kiểm thử: website nhà sách **Sahafa** – https://sahafa.dungcan.id.vn

Công cụ: **Selenium 4 + pytest (Python)**, đúng công cụ nhóm Web của môn học. Báo cáo HTML xuất bằng **pytest-html**.
Thuộc mức 2 trong sheet 13 của bộ mẫu biểu (lập trình cơ bản + gọi giao diện lập trình).

## Cấu trúc

```
kichban_tu_dong/                 Mã nguồn kịch bản tự động (tên thư mục theo quy ước nộp bài)
  requirements.txt               Thư viện cần cài
  pytest.ini                     Cấu hình pytest (tự xuất bao_cao/report.html)
  conftest.py                    Mở/đóng Chrome, giả lập điện thoại, chụp màn hình khi lỗi
  locators.py                    Toàn bộ cách xác định phần tử – giao diện đổi thì sửa ở đây
  pages/                         Page Object: BasePage, HomePage, AuthModal, BookDetailPage
  du_lieu/tu_khoa_tim_kiem.csv   Bộ dữ liệu cho kịch bản tìm kiếm
  tests/                         Các bài kiểm thử (KBA-01 … KBA-07)
  bao_cao/                       report.html, junit_lan*.xml, ảnh chụp khi lỗi
  run_log.md                     Kết quả 3 lần chạy liên tiếp
  chay_kiem_thu.py               Chạy cả đợt theo kế hoạch: kiểm tra nhanh, 3 lượt, điền hồ sơ, đánh giá
  fill_excel.py                  Điền kết quả chạy vào hồ sơ kiểm thử Excel (khai báo mã TC, KB, YC, PT, DL)
INT1401_Nhom08_HoSoKiemThu.xlsx  Hồ sơ kiểm thử (bộ mẫu biểu của môn) đã điền
BUG_REPORT.md                    Tóm tắt các lỗi phát hiện được
```

| Mã KBA | File | Nội dung | Số ca |
|---|---|---|---|
| KBA-01 | tests/test_home.py | Trang chủ, Flash Sale, ảnh lỗi, lỗi JS, hiệu năng | 11 |
| KBA-02 | tests/test_search.py | Tìm kiếm (dữ liệu từ CSV), XSS, lọc danh mục | 13 |
| KBA-03 | tests/test_book_detail.py | Chi tiết sách, giá trị biên số lượng, giỏ hàng/thanh toán khi chưa đăng nhập | 14 |
| KBA-04 | tests/test_auth.py | Đăng nhập/đăng ký: kiểm thử âm, SQL Injection | 11 |
| KBA-05 | tests/test_api.py | API sách và đăng nhập (requests) | 12 |
| KBA-06 | tests/test_pages.py | 11 trang tĩnh, trang 404 | 3 |
| KBA-07 | tests/test_responsive.py | Giao diện điện thoại (Pixel 7) | 2 |

## Cài đặt

Cần Python 3.10+ và trình duyệt Chrome. Selenium tự tải ChromeDriver phù hợp.

```powershell
cd kichban_tu_dong
```

```powershell
pip install -r requirements.txt
```

## Chạy

### Cả đợt kiểm thử theo kế hoạch (sheet 04, 09)

Đóng file Excel hồ sơ trước, rồi chạy:

```powershell
python chay_kiem_thu.py
```

Script này làm lần lượt (khoảng 6 phút, mỗi lượt khoảng 1 phút 45 giây):
1. **Kiểm tra nhanh** (`pytest -m smoke`). Nếu không đạt thì tạm dừng, không chạy tiếp.
2. **Chạy toàn bộ 3 lượt liên tiếp**, lưu `bao_cao/junit_lan1..3.xml` và `console_lan1..3.txt`.
3. **Điền hồ sơ Excel** và tạo `run_log.md`.
4. **In kết quả 5 tiêu chuẩn hoàn thành** (kế hoạch, mục 12).

Chỉ đánh giá lại kết quả đã có, không chạy lại:

```powershell
python chay_kiem_thu.py --chi-danh-gia
```

### Chạy một lượt

Báo cáo ở `kichban_tu_dong/bao_cao/report.html`, có thêm cột Mã TC, Kịch bản, Yêu cầu, Ưu tiên:

```powershell
pytest
```

Không nên chạy song song (`--song-song 4` hoặc `pytest -n 4`) khi lấy kết quả chính thức. Đã đo ngày 09/12/2026: máy chủ Sahafa không chịu được 2–4 Chrome tải trang cùng lúc, sinh thêm 8–12 ca timeout giả. Cũng đừng chạy hai đợt cùng lúc.

Cả lượt dùng chung **một** Chrome; trước mỗi test, `conftest.py` dọn sạch cookie, localStorage, sessionStorage, tab thừa, alert, request bị chặn và nhật ký, nên mỗi test vẫn bắt đầu như trên Chrome mới. Muốn mỗi test một Chrome riêng như trước (chậm hơn khoảng 3 lần): `pytest --chrome-rieng`.

Trước mỗi lượt, `conftest.py` tự kiểm tra website và API. Nếu một trong hai không trả về 200, pytest dừng với mã thoát 3 (kế hoạch, mục 11).

### Chạy theo kịch bản, ưu tiên

Mỗi test được gắn nhãn (marker) theo hồ sơ:

```powershell
pytest -m KB04
```

```powershell
pytest -m uu_tien_cao
```

```powershell
pytest -m smoke
```

Mở cửa sổ Chrome để xem khi chạy (mặc định chạy ẩn):

```powershell
pytest --headed
```

Chạy riêng một kịch bản hoặc một ca:

```powershell
pytest tests/test_search.py
```

```powershell
pytest -k tc_cart_02
```

Ca `TC_AUTH_11` (đăng nhập thành công) cần tài khoản test – không ghi mật khẩu vào code:

```powershell
$env:TEST_EMAIL="email_test@example.com"; $env:TEST_PASSWORD="matkhau"; pytest tests/test_auth.py
```

## Nguyên tắc đã áp dụng

- Không dùng `time.sleep`: mọi chỗ chờ đều là chờ tường minh (`WebDriverWait` + `expected_conditions`).
- Tổ chức theo Page Object: bài kiểm thử không chứa locator, chỉ gọi hàm của trang.
- Ca đăng ký sai **chặn request** `/api/auth/register` (Chrome DevTools Protocol) nên không tạo tài khoản rác trên hệ thống thật.
- Bài lỗi tự chụp màn hình, gắn thẳng vào báo cáo HTML (bằng chứng cho sheet 11).
