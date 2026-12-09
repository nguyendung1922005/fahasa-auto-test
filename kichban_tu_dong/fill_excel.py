"""Điền kết quả chạy kiểm thử (bao_cao/junit_lan*.xml) vào hồ sơ kiểm thử Excel của môn học.

Cách chạy (trong thư mục kichban_tu_dong):  python fill_excel.py
"""
import glob, os, re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from copy import copy
import openpyxl

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..') + '/'
SRC = ROOT + '[Class 6] INT1401_BoMauBieu_KiemThu.xlsx'
OUT = ROOT + 'INT1401_Nhom08_HoSoKiemThu.xlsx'
VN = timezone(timedelta(hours=7))
ENV = 'Windows 11, Chrome 158 (Selenium 4.51), cửa sổ 1366x768, chạy ẩn'
ENV_MOBILE = 'Windows 11, Chrome 158 giả lập điện thoại Pixel 7 (412x915)'
VERSION = 'Bản triển khai trên sahafa.dungcan.id.vn ngày 08/12/2026'

H = 'Đã mở https://sahafa.dungcan.id.vn'
NL = 'Chưa đăng nhập. ' + H
POP = NL + '. Đã mở popup Đăng nhập (hover icon tài khoản > Đăng nhập)'
REG = POP + ', chuyển sang tab Đăng ký. Request /api/auth/register bị chặn để không tạo tài khoản rác'
API = 'Có kết nối mạng tới https://sahafa.dungcan.id.vn/api'

# (mã TC, [không dùng], tiêu đề, loại ca, tiền điều kiện, dữ liệu, các bước, kết quả mong đợi, ưu tiên, tệp, mã lỗi)
TCS = [
 # ---- Trang chủ
 ('TC_HOME_01', ['TC_HOME_01'], 'Trang chủ tải thành công với đúng tiêu đề', 'Luồng chính', 'Có kết nối mạng', 'URL: /', '1. Mở trang chủ|2. Đọc tiêu đề tab', 'Trang tải xong, tiêu đề tab là "SAHAFA - BOOK STORE"', 'Cao', 'home', ''),
 ('TC_HOME_02', ['TC_HOME_02'], 'Header hiển thị logo, ô tìm kiếm, giỏ hàng', 'Luồng chính', H, 'Không', '1. Quan sát header', 'Logo Sahafa, ô tìm kiếm (nhập được) và icon giỏ hàng đều hiển thị', 'Cao', 'home', ''),
 ('TC_HOME_03', ['TC_HOME_03'], 'Hiển thị đủ các khu vực nội dung chính', 'Luồng chính', H, 'Không', '1. Cuộn hết trang chủ|2. Kiểm tra các tiêu đề khu vực', 'Có đủ: Top Bán Chạy Nhất, Flash Sale (Kết thúc trong), Danh mục sách, Xu hướng mua sắm, Sách mới tuyển chọn, Gợi ý cho bạn', 'Trung bình', 'home', ''),
 ('TC_HOME_04', ['TC_HOME_04'], '"Top Bán Chạy Nhất" khớp dữ liệu API', 'Luồng chính', H, 'API: /api/books?sort=total_sold&order=DESC&limit=4', '1. Gọi API lấy 4 sách bán chạy nhất|2. Đọc 4 sách ở khu Top Bán Chạy', '4 sách trên giao diện trùng với 4 sách API trả về (sắp xếp theo lượt bán giảm dần)', 'Trung bình', 'home', ''),
 ('TC_HOME_05', ['TC_HOME_05'], 'Click sách ở trang chủ mở trang chi tiết', 'Luồng chính', H, 'Sách bán chạy nhất (lấy từ API /api/books?sort=total_sold)', '1. Click thẻ sách đó ở khu Top Bán Chạy', 'Chuyển sang trang /books/..., tiêu đề h1 đúng tên sách đã click', 'Cao', 'home', ''),
 ('TC_HOME_06', ['TC_HOME_06'], 'Click logo quay về trang chủ', 'Luồng chính', 'Đang ở trang /books/the-hobbit', 'Không', '1. Click logo Sahafa', 'Quay về URL /', 'Thấp', 'home', ''),
 ('TC_HOME_07', ['TC_HOME_07'], 'Đồng hồ đếm ngược Flash Sale chạy', 'Luồng chính', H, 'Không', '1. Đọc giá trị đồng hồ|2. Chờ 2,5 giây|3. Đọc lại', 'Giá trị đồng hồ thay đổi (đang đếm ngược)', 'Thấp', 'home', ''),
 ('TC_HOME_08', ['TC_HOME_08'], 'Không có ảnh bị lỗi trên trang chủ', 'Phi chức năng', H, 'Không', '1. Cuộn hết trang để tải ảnh|2. Kiểm tra mọi thẻ img', 'Không có ảnh nào tải lỗi (naturalWidth = 0)', 'Thấp', 'home', ''),
 ('TC_HOME_09', ['TC_HOME_09'], 'Không có lỗi JavaScript khi tải trang chủ', 'Phi chức năng', H, 'Không', '1. Tải lại trang|2. Thu thập console error và lỗi JS', 'Không có lỗi console / lỗi JS chưa bắt', 'Trung bình', 'home', ''),
 ('TC_HOME_10', ['TC_HOME_10'], 'Hiệu năng: trang chủ DOMContentLoaded dưới 5 giây', 'Phi chức năng', H, 'Ngưỡng: 5000 ms', '1. Mở trang chủ|2. Đọc Navigation Timing', 'DOMContentLoaded < 5000 ms', 'Trung bình', 'home', ''),
 ('TC_HOME_11', ['TC_HOME_11'], 'Nhãn % giảm giá Flash Sale khớp giá thực tế', 'Luồng chính', API, 'API: /api/books/flash-sale', '1. Lấy danh sách flash sale|2. Tính % giảm = 1 - giá bán / giá gốc|3. So với nhãn discount', 'Nhãn % lệch không quá 1% so với % giảm thực tế', 'Cao', 'home', 'BUG-06'),
 # ---- Tìm kiếm
 ('TC_SEARCH_01', ['TC_SEARCH_01'], 'Tìm theo tên sách, nhấn Enter', 'Luồng chính', H, 'Từ khóa: hobbit', '1. Nhập "hobbit" vào ô tìm kiếm|2. Nhấn Enter', 'URL /books?search=hobbit, "Tìm thấy 1 cuốn sách", hiện The Hobbit', 'Cao', 'search', ''),
 ('TC_SEARCH_02', ['TC_SEARCH_02'], 'Tìm bằng nút kính lúp', 'Luồng thay thế', H, 'Từ khóa: Sapiens', '1. Nhập "Sapiens"|2. Bấm nút kính lúp', 'Hiện sách Sapiens', 'Trung bình', 'search', ''),
 ('TC_SEARCH_03', ['TC_SEARCH_03'], 'Tìm theo tên tác giả', 'Luồng chính', H, 'Từ khóa: Tolkien', '1. Nhập "Tolkien"|2. Nhấn Enter', 'Tìm thấy ≥ 1 sách, mọi kết quả có tác giả Tolkien (placeholder ghi "Tìm kiếm sách, tác giả...")', 'Cao', 'search', 'BUG-04'),
 ('TC_SEARCH_04', ['TC_SEARCH_04'], 'Tìm kiếm không phân biệt hoa thường', 'Luồng chính', H, 'Từ khóa: HoBBiT', '1. Nhập "HoBBiT"|2. Nhấn Enter', 'Hiện The Hobbit', 'Trung bình', 'search', ''),
 ('TC_SEARCH_05', ['TC_SEARCH_05'], 'Tự loại bỏ khoảng trắng thừa đầu/cuối', 'Biên', H, 'Từ khóa: "   hobbit   "', '1. Nhập từ khóa có 3 khoảng trắng hai đầu|2. Nhấn Enter', 'Hiện The Hobbit như khi nhập "hobbit"', 'Trung bình', 'search', 'BUG-07'),
 ('TC_SEARCH_06', ['TC_SEARCH_06'], 'Tìm kiếm tiếng Việt có dấu', 'Luồng chính', H, 'Từ khóa: Bạch Dạ Hành', '1. Nhập "Bạch Dạ Hành"|2. Nhấn Enter', 'Hiện sách Bạch Dạ Hành', 'Trung bình', 'search', ''),
 ('TC_SEARCH_07', ['TC_SEARCH_07'], 'Từ khóa không tồn tại hiển thị thông báo', 'Lớp tương đương không hợp lệ', H, 'Từ khóa: zzqqxxkhongtontai', '1. Nhập từ khóa|2. Nhấn Enter|3. Bấm "Về trang chủ"', 'Hiện "Tìm thấy 0 cuốn sách" và "Không tìm thấy sách hoặc tác giả nào phù hợp."; nút Về trang chủ quay về /', 'Trung bình', 'search', ''),
 ('TC_SEARCH_08', ['TC_SEARCH_08'], 'Từ khóa rỗng không thực hiện tìm kiếm', 'Biên', H, 'Từ khóa: rỗng', '1. Để trống ô tìm kiếm|2. Nhấn Enter', 'Không chuyển sang trang kết quả tìm kiếm', 'Thấp', 'search', ''),
 ('TC_SEARCH_09', ['TC_SEARCH_09'], 'Chống XSS qua ô tìm kiếm', 'Lớp tương đương không hợp lệ', H, 'Từ khóa: <img src=x onerror=alert(1)>', '1. Nhập chuỗi XSS|2. Nhấn Enter|3. Theo dõi hộp thoại alert', 'Không có alert nào; chuỗi được hiển thị nguyên văn dưới dạng chữ', 'Cao', 'search', ''),
 ('TC_SEARCH_10', ['TC_SEARCH_10'], 'Gợi ý hiển thị khi đang gõ', 'Luồng chính', H, 'Gõ từng ký tự: hob', '1. Gõ "hob" vào ô tìm kiếm (không nhấn Enter)', 'Danh sách gợi ý dưới ô tìm kiếm có The Hobbit', 'Thấp', 'search', ''),
 ('TC_SEARCH_11', ['TC_SEARCH_11'], 'Ký tự đặc biệt / SQL không làm lỗi trang', 'Lớp tương đương không hợp lệ', H, "Từ khóa: ' OR 1=1 -- %_&", '1. Nhập chuỗi|2. Nhấn Enter', 'Trang kết quả hiển thị bình thường, không có "Lỗi máy chủ"', 'Cao', 'search', ''),
 ('TC_FILTER_01', ['TC_FILTER_horror', 'TC_FILTER_fantasy', 'TC_FILTER_mystery'], 'Lọc theo danh mục hiển thị đúng số sách', 'Luồng chính', H, 'category = horror, fantasy, mystery; số sách mong đợi lấy từ /api/books', '1. Đếm số sách mỗi danh mục qua API|2. Mở /books?category=<slug>', 'Trang hiện "Tìm thấy N cuốn sách" với N = số sách của danh mục', 'Cao', 'search', 'BUG-03'),
 ('TC_FILTER_02', ['TC_FILTER_04'], 'Click danh mục ở trang chủ mở danh sách sách', 'Luồng chính', H, 'Danh mục: Giả Tưởng (fantasy)', '1. Click danh mục Giả Tưởng ở khu Danh mục sách', 'URL có category=fantasy và có ít nhất 1 sách', 'Cao', 'search', 'BUG-03'),
 # ---- Chi tiết sách
 ('TC_DETAIL_01', ['TC_DETAIL_01'], 'Thông tin sách khớp dữ liệu API', 'Luồng chính', NL, 'Sách: the-hobbit', '1. Gọi /api/books/the-hobbit|2. Mở /books/the-hobbit|3. So tên, giá, tác giả, NXB, mô tả, đã bán', 'Mọi thông tin trên trang khớp với API', 'Cao', 'detail', ''),
 ('TC_DETAIL_02', ['TC_DETAIL_02'], 'Sách còn hàng: hiện "Còn hàng", nút mua bấm được', 'Luồng chính', NL, 'Sách: the-hobbit', '1. Mở /books/the-hobbit', 'Hiện "Còn hàng"; nút Thêm vào giỏ và Mua Ngay bật', 'Cao', 'detail', ''),
 ('TC_DETAIL_03', ['TC_DETAIL_03'], 'Sách hết hàng: hiện "Hết hàng", khóa nút mua', 'Chuyển trạng thái', NL, 'Sách: sach-het', '1. Mở /books/sach-het', 'Hiện "Hết hàng"; nút Thêm vào giỏ và Mua Ngay bị khóa', 'Cao', 'detail', ''),
 ('TC_DETAIL_04', ['TC_DETAIL_04'], 'Nút + / - thay đổi số lượng', 'Luồng chính', NL, 'Sách: the-hobbit', '1. Bấm + hai lần|2. Bấm - một lần', 'Số lượng 1 → 3 → 2', 'Trung bình', 'detail', ''),
 ('TC_DETAIL_05', ['TC_DETAIL_05'], 'Biên dưới: số lượng không nhỏ hơn 1', 'Biên', NL, 'Số lượng ban đầu = 1', '1. Bấm - hai lần', 'Số lượng vẫn là 1', 'Trung bình', 'detail', ''),
 ('TC_DETAIL_06', ['TC_DETAIL_06'], 'Biên trên: số lượng không vượt tồn kho', 'Biên', NL, 'Sách có tồn kho nhỏ nhất (lấy từ API, lúc chạy là 9)', '1. Mở sách|2. Bấm + (tồn kho + 3) lần', 'Số lượng dừng ở tồn kho', 'Cao', 'detail', 'BUG-05'),
 ('TC_DETAIL_07', ['TC_DETAIL_07'], 'Ô số lượng không cho nhập tay', 'Luồng chính', NL, 'Sách: the-hobbit', '1. Thử nhập vào ô số lượng', 'Ô số lượng readonly', 'Thấp', 'detail', ''),
 ('TC_DETAIL_08', ['TC_DETAIL_08'], 'Slug không tồn tại hiển thị thông báo', 'Ngoại lệ', NL, 'URL: /books/khong-ton-tai-abc123', '1. Mở URL|2. Bấm "Quay lại trang chủ"', 'Hiện "Không tìm thấy sách này."; nút quay về /', 'Trung bình', 'detail', ''),
 ('TC_DETAIL_09', ['TC_DETAIL_09'], 'Breadcrumb "Trang chủ" quay về trang chủ', 'Luồng chính', 'Đang ở /books/the-hobbit', 'Không', '1. Click "Trang chủ" trên breadcrumb', 'Quay về URL /', 'Thấp', 'detail', ''),
 ('TC_DETAIL_10', ['TC_DETAIL_10'], 'Mọi sách có giá bán hợp lệ (> 0)', 'Lớp tương đương không hợp lệ', API, 'Toàn bộ sách từ /api/books?limit=1000', '1. Lấy toàn bộ sách|2. Kiểm tra giá từng sách', 'Mọi sách có giá > 0', 'Thấp', 'detail', 'BUG-08'),
 ('TC_CART_01', ['TC_CART_01'], '"Thêm vào giỏ" khi chưa đăng nhập yêu cầu đăng nhập', 'Ngoại lệ', NL, 'Sách: the-hobbit', '1. Mở sách|2. Bấm Thêm vào giỏ', 'Thông báo "Vui lòng đăng nhập để mua sắm!", ở lại trang sách', 'Cao', 'detail', ''),
 ('TC_CART_02', ['TC_CART_02'], '"Mua Ngay" khi chưa đăng nhập không vào thanh toán', 'Ngoại lệ', NL, 'Sách: the-hobbit', '1. Mở sách|2. Bấm Mua Ngay', 'Thông báo yêu cầu đăng nhập và KHÔNG chuyển sang /checkout', 'Cao', 'detail', 'BUG-01'),
 ('TC_CART_03', ['TC_CART_03'], 'Giỏ hàng trống khi chưa đăng nhập', 'Luồng chính', NL, 'URL: /cart', '1. Mở /cart|2. Bấm "MUA SẮM NGAY"', 'Hiện "Giỏ Hàng (0 sản phẩm)", "Giỏ hàng của bạn đang trống."; nút chuyển khỏi /cart', 'Trung bình', 'detail', ''),
 ('TC_CART_04', ['TC_CART_04'], 'Truy cập thẳng /checkout khi chưa đăng nhập bị chặn', 'Ngoại lệ', NL, 'URL: /checkout', '1. Mở thẳng /checkout', 'Không hiện form "ĐỊA CHỈ GIAO HÀNG" (chuyển hướng hoặc yêu cầu đăng nhập)', 'Cao', 'detail', 'BUG-02'),
 # ---- Đăng nhập / Đăng ký
 ('TC_AUTH_01', ['TC_AUTH_01'], 'Mở popup đăng nhập từ header', 'Luồng chính', NL, 'Không', '1. Hover icon tài khoản|2. Bấm Đăng nhập', 'Popup hiện ô Email, Mật khẩu, link Quên mật khẩu', 'Cao', 'auth', ''),
 ('TC_AUTH_02', ['TC_AUTH_02'], 'Chuyển sang tab Đăng ký hiển thị đủ trường', 'Luồng chính', POP, 'Không', '1. Bấm tab Đăng ký', 'Hiện Họ tên, Email, Mật khẩu, nút Đăng ký', 'Trung bình', 'auth', ''),
 ('TC_AUTH_03', ['TC_AUTH_03'], 'Nút "Hiện" hiển thị mật khẩu', 'Luồng chính', POP, 'Mật khẩu: abc12345', '1. Nhập mật khẩu|2. Bấm "Hiện"', 'Ô mật khẩu đổi type từ password sang text', 'Thấp', 'auth', ''),
 ('TC_AUTH_04', ['TC_AUTH_04'], 'Bỏ trống email và mật khẩu bị chặn', 'Lớp tương đương không hợp lệ', POP, 'Email: rỗng, Mật khẩu: rỗng', '1. Bấm Đăng nhập', 'Trình duyệt báo trường bắt buộc; không gửi request /api/auth/login', 'Cao', 'auth', ''),
 ('TC_AUTH_05', ['TC_AUTH_05'], 'Email sai định dạng bị chặn', 'Lớp tương đương không hợp lệ', POP, 'Email: email-sai-dinh-dang, Mật khẩu: Matkhau123', '1. Nhập dữ liệu|2. Bấm Đăng nhập', 'Báo lỗi định dạng email', 'Trung bình', 'auth', ''),
 ('TC_AUTH_06', ['TC_AUTH_06'], 'Đăng nhập sai thông tin hiển thị lỗi', 'Lớp tương đương không hợp lệ', POP, 'Email: khongtontai_autotest@example.com, Mật khẩu: SaiMatKhau123', '1. Nhập dữ liệu|2. Bấm Đăng nhập', 'API trả 4xx; hiện "Email hoặc mật khẩu không đúng"; vẫn ở popup', 'Cao', 'auth', ''),
 ('TC_AUTH_07', ['TC_AUTH_07'], 'Chống SQL Injection ở form đăng nhập', 'Lớp tương đương không hợp lệ', POP, "Email: admin@sahafa.com, Mật khẩu: ' OR '1'='1' --", '1. Nhập dữ liệu|2. Bấm Đăng nhập', 'API trả 4xx (không đăng nhập được, không lỗi 5xx)', 'Cao', 'auth', ''),
 ('TC_AUTH_08', ['TC_AUTH_08'], 'Đăng ký: email sai định dạng bị chặn', 'Lớp tương đương không hợp lệ', REG, 'Họ tên: Nguyễn Văn Test, Email: abc, Mật khẩu: Matkhau123', '1. Nhập dữ liệu|2. Bấm Đăng ký', 'Báo lỗi định dạng email', 'Trung bình', 'auth', ''),
 ('TC_AUTH_09', ['TC_AUTH_09'], 'Đăng ký: mật khẩu dưới 8 ký tự bị chặn', 'Biên', REG, 'Họ tên: Nguyễn Văn Test, Email hợp lệ ngẫu nhiên, Mật khẩu: 123', '1. Nhập dữ liệu|2. Bấm Đăng ký', 'Form không gửi request đăng ký (placeholder yêu cầu tối thiểu 8 ký tự)', 'Cao', 'auth', ''),
 ('TC_AUTH_10', ['TC_AUTH_10'], 'Đăng ký: bỏ trống họ tên bị chặn', 'Lớp tương đương không hợp lệ', REG, 'Họ tên: rỗng, Email hợp lệ, Mật khẩu: Matkhau123', '1. Nhập dữ liệu|2. Bấm Đăng ký', 'Form không gửi request đăng ký', 'Trung bình', 'auth', ''),
 ('TC_AUTH_11', ['TC_AUTH_11'], 'Đăng nhập thành công với tài khoản hợp lệ', 'Luồng chính', POP + '. Có tài khoản test (biến môi trường TEST_EMAIL, TEST_PASSWORD)', 'Tài khoản test của nhóm', '1. Nhập email, mật khẩu đúng|2. Bấm Đăng nhập', 'API trả 200, popup đóng, ở trạng thái đã đăng nhập', 'Cao', 'auth', ''),
 # ---- API
 ('TC_API_01', ['TC_API_01'], 'GET /api/books trả danh sách hợp lệ', 'Luồng chính', API, 'GET /api/books', '1. Gửi request|2. Kiểm tra status và cấu trúc JSON', '200, success = true, data là mảng không rỗng, mỗi sách có book_id, book_title, book_slug, price', 'Cao', 'api', ''),
 ('TC_API_02', ['TC_API_02'], 'Tham số limit giới hạn số bản ghi', 'Biên', API, 'GET /api/books?limit=4', '1. Gửi request', 'data có ≤ 4 phần tử', 'Trung bình', 'api', ''),
 ('TC_API_03', ['TC_API_03'], 'Sắp xếp theo total_sold giảm dần', 'Luồng chính', API, 'GET /api/books?sort=total_sold&order=DESC&limit=10', '1. Gửi request|2. Kiểm tra thứ tự total_sold', 'total_sold giảm dần', 'Trung bình', 'api', ''),
 ('TC_API_04', ['TC_API_04'], 'Tìm kiếm qua API trả kết quả liên quan', 'Luồng chính', API, 'GET /api/books?search=hobbit', '1. Gửi request', 'Có kết quả, mọi tên sách chứa "hobbit"', 'Trung bình', 'api', ''),
 ('TC_API_05', ['TC_API_05'], 'GET /api/books/genres có slug duy nhất', 'Luồng chính', API, 'GET /api/books/genres', '1. Gửi request|2. Kiểm tra trùng slug', 'Danh sách không rỗng, genre_slug không trùng', 'Thấp', 'api', ''),
 ('TC_API_06', ['TC_API_06'], 'Chi tiết sách theo slug', 'Luồng chính', API, 'GET /api/books/the-hobbit', '1. Gửi request', '200, book_title = The Hobbit, stock_quantity ≥ 0, có tác giả', 'Cao', 'api', ''),
 ('TC_API_07', ['TC_API_07'], 'Slug không tồn tại trả 404', 'Ngoại lệ', API, 'GET /api/books/khong-ton-tai-abc123', '1. Gửi request', 'HTTP 404', 'Trung bình', 'api', ''),
 ('TC_API_08', ['TC_API_08_horror', 'TC_API_08_fantasy'], 'Lọc theo category không gây lỗi máy chủ', 'Luồng chính', API, 'GET /api/books?category=horror và ?category=fantasy', '1. Gửi từng request', 'HTTP 200', 'Cao', 'api', 'BUG-03'),
 ('TC_API_09', ['TC_API_09'], 'Đăng nhập sai qua API trả 400/401 kèm thông báo', 'Lớp tương đương không hợp lệ', API, 'POST /api/auth/login {email: khongtontai_autotest@example.com, password: SaiMatKhau123}', '1. Gửi request', '400 hoặc 401, success = false, có message', 'Cao', 'api', ''),
 ('TC_API_10', ['TC_API_10'], 'Đăng nhập thiếu trường trả lỗi 4xx', 'Lớp tương đương không hợp lệ', API, 'POST /api/auth/login {}', '1. Gửi request', 'Status 4xx, không phải 5xx', 'Trung bình', 'api', ''),
 ('TC_API_11', ['TC_API_11'], 'Flash sale: giá sau giảm không lớn hơn giá gốc', 'Luồng chính', API, 'GET /api/books/flash-sale', '1. Gửi request|2. So price với oldPrice', 'price ≤ oldPrice với mọi sách', 'Trung bình', 'api', ''),
 ('TC_API_12', ['TC_API_12'], 'Thời gian phản hồi API dưới 2 giây', 'Phi chức năng', API, 'GET /api/books?limit=10; ngưỡng 2000 ms', '1. Gửi request, đo thời gian', 'Phản hồi < 2000 ms', 'Trung bình', 'api', ''),
 # ---- Trang tĩnh
 ('TC_NAV_01', ['TC_NAV /'], 'Các trang tĩnh tải được và có nội dung', 'Luồng chính', NL, '11 trang: /about, /blog, /flash-sale, /gift-card, /trending, /new-arrivals, /suggestions, 3 trang /policy/..., /store-system', '1. Mở lần lượt từng trang', 'HTTP 200, không hiện "Trang không tìm thấy", nội dung chính > 20 ký tự', 'Trung bình', 'pages', ''),
 ('TC_NAV_02', ['TC_NAV_404'], 'Đường dẫn không tồn tại hiển thị trang 404', 'Ngoại lệ', NL, 'URL: /trang-khong-ton-tai-xyz', '1. Mở URL|2. Bấm "Về trang chủ"', 'Hiện 404, "Trang không tìm thấy"; nút quay về /', 'Trung bình', 'pages', ''),
 ('TC_NAV_03', ['TC_NAV_FOOTER'], 'Link chính sách trong popup đăng nhập trỏ tới trang thật', 'Luồng chính', POP, 'Không', '1. Đọc href của link "Điều khoản sử dụng" và "Chính sách bảo mật"', 'href trỏ tới trang /policy/... (không phải "#")', 'Thấp', 'pages', 'BUG-09'),
 # ---- Responsive
 ('TC_RESP_01', ['TC_RESP /'], 'Không tràn ngang trên điện thoại', 'Phi chức năng', 'Giả lập Pixel 7', '4 trang: /, /books/the-hobbit, /books?search=hobbit, /cart', '1. Mở từng trang|2. So scrollWidth với chiều rộng màn hình', 'Trang không rộng hơn màn hình', 'Trung bình', 'resp', ''),
 ('TC_RESP_02', ['TC_RESP_SEARCH'], 'Tìm kiếm dùng được trên điện thoại', 'Phi chức năng', 'Giả lập Pixel 7. ' + H, 'Từ khóa: hobbit', '1. Nhập "hobbit"|2. Nhấn Enter', 'Ô tìm kiếm hiển thị; hiện The Hobbit', 'Trung bình', 'resp', ''),
]

FILES = {
 'home': 'tests/test_home.py', 'search': 'tests/test_search.py', 'detail': 'tests/test_book_detail.py',
 'auth': 'tests/test_auth.py', 'api': 'tests/test_api.py', 'pages': 'tests/test_pages.py', 'resp': 'tests/test_responsive.py',
}

# Kịch bản kiểm thử (sheet 05): (mã KB, cụm chức năng, tên kịch bản, tình huống sử dụng, vai, kỹ thuật, ưu tiên, các TC)
K = 'Khách (chưa đăng nhập)'
SCENARIOS = [
 ('KB-01', 'Trang chủ', 'Xem trang chủ và điều hướng', 'Khách mở trang chủ, xem header và các khu vực, bấm vào sách hoặc logo để đi tới trang khác', K, 'Kiểm thử khám phá', 'Cao',
  ['TC_HOME_01', 'TC_HOME_02', 'TC_HOME_03', 'TC_HOME_05', 'TC_HOME_06']),
 ('KB-02', 'Trang chủ', 'Dữ liệu Top bán chạy và Flash Sale', 'Khách xem danh sách bán chạy và khu Flash Sale; số liệu, đồng hồ đếm ngược và % giảm giá phải đúng với dữ liệu hệ thống', K, 'Đoán lỗi', 'Cao',
  ['TC_HOME_04', 'TC_HOME_07', 'TC_HOME_11']),
 ('KB-03', 'Trang chủ', 'Chất lượng tải trang chủ', 'Khách mở trang chủ: ảnh không lỗi, không có lỗi JavaScript, tải xong trong thời gian cho phép', K, 'Đoán lỗi', 'Trung bình',
  ['TC_HOME_08', 'TC_HOME_09', 'TC_HOME_10']),
 ('KB-04', 'Tìm kiếm', 'Tìm sách với từ khóa hợp lệ', 'Khách tìm sách theo tên, tác giả, chữ hoa/thường, có dấu, có khoảng trắng thừa, bằng Enter hoặc nút tìm, và xem gợi ý khi gõ', K, 'Lớp tương đương và giá trị biên', 'Cao',
  ['TC_SEARCH_01', 'TC_SEARCH_02', 'TC_SEARCH_03', 'TC_SEARCH_04', 'TC_SEARCH_05', 'TC_SEARCH_06', 'TC_SEARCH_10']),
 ('KB-05', 'Tìm kiếm', 'Tìm kiếm với từ khóa không hợp lệ', 'Khách nhập từ khóa rỗng, không tồn tại, chứa mã độc (XSS) hoặc câu lệnh SQL vào ô tìm kiếm', K, 'Lớp tương đương', 'Cao',
  ['TC_SEARCH_07', 'TC_SEARCH_08', 'TC_SEARCH_09', 'TC_SEARCH_11']),
 ('KB-06', 'Danh mục', 'Duyệt sách theo danh mục', 'Khách chọn một danh mục (ở trang chủ hoặc qua URL) để xem các sách thuộc danh mục đó', K, 'Lớp tương đương', 'Cao',
  ['TC_FILTER_01', 'TC_FILTER_02']),
 ('KB-07', 'Chi tiết sách', 'Xem thông tin và tình trạng kho của sách', 'Khách mở trang chi tiết của sách còn hàng, hết hàng hoặc không tồn tại; thông tin và giá phải đúng', K, 'Chuyển trạng thái', 'Cao',
  ['TC_DETAIL_01', 'TC_DETAIL_02', 'TC_DETAIL_03', 'TC_DETAIL_08', 'TC_DETAIL_09', 'TC_DETAIL_10']),
 ('KB-08', 'Chi tiết sách', 'Chọn số lượng mua', 'Khách tăng/giảm số lượng bằng nút + / - tới giới hạn dưới (1) và giới hạn trên (tồn kho)', K, 'Giá trị biên', 'Cao',
  ['TC_DETAIL_04', 'TC_DETAIL_05', 'TC_DETAIL_06', 'TC_DETAIL_07']),
 ('KB-09', 'Giỏ hàng, thanh toán', 'Mua hàng khi chưa đăng nhập', 'Khách chưa đăng nhập bấm "Thêm vào giỏ", "Mua Ngay", mở giỏ hàng hoặc vào thẳng trang thanh toán', K, 'Bảng quyết định', 'Cao',
  ['TC_CART_01', 'TC_CART_02', 'TC_CART_03', 'TC_CART_04']),
 ('KB-10', 'Tài khoản', 'Đăng nhập', 'Khách mở popup đăng nhập, nhập thông tin trống, sai định dạng, sai mật khẩu, chuỗi SQL Injection hoặc tài khoản đúng', K, 'Lớp tương đương và giá trị biên', 'Cao',
  ['TC_AUTH_01', 'TC_AUTH_03', 'TC_AUTH_04', 'TC_AUTH_05', 'TC_AUTH_06', 'TC_AUTH_07', 'TC_AUTH_11']),
 ('KB-11', 'Tài khoản', 'Đăng ký tài khoản', 'Khách chuyển sang tab Đăng ký và nhập email sai, mật khẩu quá ngắn hoặc bỏ trống họ tên', K, 'Lớp tương đương và giá trị biên', 'Trung bình',
  ['TC_AUTH_02', 'TC_AUTH_08', 'TC_AUTH_09', 'TC_AUTH_10']),
 ('KB-12', 'API', 'API sách', 'Ứng dụng gọi API lấy danh sách, tìm kiếm, sắp xếp, lọc, chi tiết sách và flash sale', 'Hệ thống / ứng dụng khách', 'Lớp tương đương và giá trị biên', 'Cao',
  ['TC_API_01', 'TC_API_02', 'TC_API_03', 'TC_API_04', 'TC_API_05', 'TC_API_06', 'TC_API_07', 'TC_API_08', 'TC_API_11', 'TC_API_12']),
 ('KB-13', 'API', 'API đăng nhập', 'Ứng dụng gửi yêu cầu đăng nhập sai hoặc thiếu trường tới API', 'Hệ thống / ứng dụng khách', 'Lớp tương đương', 'Trung bình',
  ['TC_API_09', 'TC_API_10']),
 ('KB-14', 'Trang thông tin', 'Các trang tĩnh và trang 404', 'Khách mở các trang giới thiệu, chính sách, liên hệ..., một đường dẫn không tồn tại và các link chính sách', K, 'Đoán lỗi', 'Trung bình',
  ['TC_NAV_01', 'TC_NAV_02', 'TC_NAV_03']),
 ('KB-15', 'Giao diện điện thoại', 'Dùng website trên điện thoại', 'Khách mở website trên màn hình điện thoại và tìm kiếm sách', K, 'Kiểm thử khám phá', 'Trung bình',
  ['TC_RESP_01', 'TC_RESP_02']),
]
KB_OF = {tc: kb[0] for kb in SCENARIOS for tc in kb[7]}

# Phân tích lớp tương đương và giá trị biên (sheet 06). Dấu | = xuống dòng trong ô.
# (mã PT, điều kiện đầu vào, miền hợp lệ, lớp hợp lệ, lớp không hợp lệ, giá trị biên, giá trị đại diện, các TC)
PARTITIONS = [
 ('PT-01', 'Từ khóa tìm kiếm (ô tìm kiếm ở header)', 'Chuỗi có ít nhất 1 ký tự khác khoảng trắng',
  'L1: đúng tên sách|L2: tên tác giả|L3: tên sách viết hoa/thường lẫn lộn|L4: tiếng Việt có dấu|L5: có khoảng trắng thừa ở đầu/cuối|L6: vài ký tự đầu của tên (gợi ý khi gõ)',
  'L7: chuỗi rỗng|L8: không khớp sách nào|L9: mã HTML/JavaScript (XSS)|L10: ký tự đặc biệt, câu lệnh SQL',
  'Rỗng (0 ký tự); có khoảng trắng ở đầu/cuối.|Chưa kiểm: chuỗi chỉ toàn khoảng trắng, từ khóa 1 ký tự',
  'L1: "hobbit", "Sapiens"; L2: "Tolkien"; L3: "HoBBiT"; L4: "Bạch Dạ Hành"; L5: "   hobbit   "; L6: "hob"; L7: ""; L8: "zzqqxxkhongtontai"; L9: "<img src=x onerror=alert(1)>"; L10: "\' OR 1=1 -- %_&"',
  ['TC_SEARCH_01', 'TC_SEARCH_02', 'TC_SEARCH_03', 'TC_SEARCH_04', 'TC_SEARCH_05', 'TC_SEARCH_06', 'TC_SEARCH_07', 'TC_SEARCH_08', 'TC_SEARCH_09', 'TC_SEARCH_10', 'TC_SEARCH_11', 'TC_API_04']),
 ('PT-02', 'Danh mục sách (tham số category)', 'Slug có trong danh sách /api/books/genres',
  'L1: slug danh mục có sách', 'L2: slug không tồn tại (chưa kiểm)',
  'Không áp dụng (giá trị rời rạc)',
  'L1: horror, fantasy, mystery; bấm danh mục "Giả Tưởng" ở trang chủ',
  ['TC_FILTER_01', 'TC_FILTER_02', 'TC_API_08']),
 ('PT-03', 'Số lượng mua ở trang chi tiết sách (nút + / -)', 'Số nguyên từ 1 đến tồn kho (stock_quantity)',
  'L1: 1 ≤ số lượng ≤ tồn kho', 'L2: nhỏ hơn 1|L3: lớn hơn tồn kho|L4: nhập tay vào ô số lượng',
  'Biên dưới: 0, 1|Biên trên: tồn kho, tồn kho + 1',
  'L1: 1 → 3 → 2 (sách the-hobbit); biên dưới: bấm "-" khi đang là 1; biên trên: sách tồn kho 9, bấm "+" 12 lần (đi qua 9, 10, 11, 12); L4: gõ phím vào ô',
  ['TC_DETAIL_04', 'TC_DETAIL_05', 'TC_DETAIL_06', 'TC_DETAIL_07']),
 ('PT-04', 'Tình trạng kho / đường dẫn sách (slug)', 'Slug tồn tại; tồn kho ≥ 0',
  'L1: tồn kho > 0 → "Còn hàng", nút mua bật|L2: tồn kho = 0 → "Hết hàng", nút mua khóa', 'L3: slug không tồn tại',
  'Tồn kho 0 và 1.|Chưa kiểm: sách có tồn kho đúng bằng 1',
  'L1: the-hobbit; L2: sach-het; L3: khong-ton-tai-abc123',
  ['TC_DETAIL_01', 'TC_DETAIL_02', 'TC_DETAIL_03', 'TC_DETAIL_08', 'TC_API_06', 'TC_API_07']),
 ('PT-05', 'Giá bán và giá Flash Sale của sách', 'Giá > 0; giá sau giảm ≤ giá gốc; % trên nhãn lệch giá thực tế không quá 1%',
  'L1: giá > 0|L2: giá sau giảm ≤ giá gốc, nhãn % đúng', 'L3: giá = 0 hoặc âm|L4: giá sau giảm > giá gốc|L5: nhãn % lệch hơn 1%',
  'Giá: 0, 1.|% giảm: lệch đúng 1% (đạt), lệch 2% (không đạt)',
  'Toàn bộ sách từ /api/books?limit=1000 và toàn bộ sách Flash Sale (phát hiện sach-het giá 0đ, nhãn -25% nhưng giảm thật 20%)',
  ['TC_DETAIL_10', 'TC_API_11', 'TC_HOME_11']),
 ('PT-06', 'Email đăng nhập', 'Bắt buộc, đúng định dạng email',
  'L1: email đúng định dạng, đã đăng ký|L2: email đúng định dạng, chưa đăng ký', 'L3: rỗng|L4: sai định dạng (không có @)|L5: thiếu trường email khi gọi API',
  'Rỗng (0 ký tự)',
  'L1: tài khoản test (biến môi trường TEST_EMAIL); L2: khongtontai_autotest@example.com; L3: ""; L4: "email-sai-dinh-dang"; L5: body {}',
  ['TC_AUTH_04', 'TC_AUTH_05', 'TC_AUTH_06', 'TC_AUTH_11', 'TC_API_09', 'TC_API_10']),
 ('PT-07', 'Mật khẩu đăng nhập', 'Bắt buộc, đúng mật khẩu của tài khoản',
  'L1: đúng mật khẩu', 'L2: rỗng|L3: sai mật khẩu|L4: chuỗi SQL Injection',
  'Rỗng (0 ký tự)',
  'L1: tài khoản test (TEST_PASSWORD); L2: ""; L3: "SaiMatKhau123"; L4: "\' OR \'1\'=\'1\' --"',
  ['TC_AUTH_04', 'TC_AUTH_06', 'TC_AUTH_07', 'TC_AUTH_11', 'TC_API_09']),
 ('PT-08', 'Họ tên khi đăng ký', 'Bắt buộc, không rỗng',
  'L1: có họ tên', 'L2: rỗng',
  'Rỗng (0 ký tự).|Chưa kiểm: họ tên 1 ký tự',
  'L1: "Nguyễn Văn Test"; L2: ""',
  ['TC_AUTH_10']),
 ('PT-09', 'Email khi đăng ký', 'Bắt buộc, đúng định dạng email',
  'L1: đúng định dạng', 'L2: sai định dạng',
  'Không áp dụng',
  'L1: email ngẫu nhiên @example.com; L2: "abc"',
  ['TC_AUTH_08']),
 ('PT-10', 'Mật khẩu khi đăng ký', 'Tối thiểu 8 ký tự (theo placeholder "Tối thiểu 8 ký tự...")',
  'L1: từ 8 ký tự trở lên', 'L2: dưới 8 ký tự',
  '7 và 8 ký tự.|Chưa kiểm hai giá trị này (mới kiểm 3 ký tự) vì 8 ký tự sẽ tạo tài khoản thật nếu không chặn request',
  'L1: "Matkhau123" (10 ký tự); L2: "123" (3 ký tự)',
  ['TC_AUTH_09']),
 ('PT-11', 'Tham số limit của API /api/books', 'Số nguyên dương',
  'L1: số nguyên dương', 'L2: 0, số âm, chữ (chưa kiểm)',
  'Chưa kiểm: 0 và 1',
  'L1: 4, 10, 1000',
  ['TC_API_01', 'TC_API_02', 'TC_API_03', 'TC_API_12']),
 ('PT-12', 'Đường dẫn trang (URL)', 'Trang có trong website',
  'L1: trang tồn tại', 'L2: trang không tồn tại',
  'Không áp dụng',
  'L1: 11 trang tĩnh (/about, /blog, /flash-sale, ..., /policy/...); L2: /trang-khong-ton-tai-xyz',
  ['TC_NAV_01', 'TC_NAV_02', 'TC_NAV_03']),
 ('PT-13', 'Thời gian tải trang / phản hồi API', 'Trang chủ: DOMContentLoaded < 5000 ms; API: < 2000 ms',
  'L1: dưới ngưỡng', 'L2: bằng hoặc vượt ngưỡng',
  '5000 ms (trang chủ), 2000 ms (API)',
  'Đo thực tế mỗi lần chạy',
  ['TC_HOME_10', 'TC_API_12']),
]
PT_OF = {}
for _p in PARTITIONS:
    for _tc in _p[7]:
        PT_OF.setdefault(_tc, []).append(_p[0])

# Dữ liệu kiểm thử (sheet 08). Dấu | = xuống dòng trong ô.
# (mã DL, tên, ca dùng, bảng/màn hình, nội dung, cách tạo, phải dọn?, cách dọn, riêng tư)
CO_SAN = 'Có sẵn trên hệ thống đang chạy; kịch bản chỉ đọc, không tạo hay sửa'
KHONG_DON = 'Không cần dọn vì kịch bản không ghi dữ liệu nào'
DATASETS = [
 ('DL-01', 'Sách còn hàng "The Hobbit"', 'TC_HOME_06, TC_DETAIL_01, 02, 04, 05, 07, 09, TC_CART_01, 02, TC_API_06, TC_RESP_01',
  'Trang /books/the-hobbit; API /api/books/the-hobbit',
  'slug: the-hobbit, tồn kho > 0 (Còn hàng).|Tên, giá, tác giả, NXB, mô tả, số đã bán: đọc từ API lúc chạy rồi so với giao diện',
  CO_SAN, 'Không', KHONG_DON, 'Không'),
 ('DL-02', 'Sách hết hàng "Sách hết"', 'TC_DETAIL_03, TC_DETAIL_10',
  'Trang /books/sach-het; API /api/books',
  'slug: sach-het, tồn kho = 0 (Hết hàng), giá 0đ (chính là BUG-08)',
  CO_SAN, 'Không', KHONG_DON, 'Không'),
 ('DL-03', 'Sách có tồn kho nhỏ nhất', 'TC_DETAIL_06',
  'API /api/books?limit=1000; trang chi tiết sách đó',
  'Sách có stock_quantity nhỏ nhất và > 0, chọn lúc chạy (ngày 08/12/2026 là 9 cuốn).|Bấm "+" (tồn kho + 3) lần',
  'Tính lúc chạy từ API, không cố định', 'Không', KHONG_DON, 'Không'),
 ('DL-04', 'Từ khóa tìm kiếm hợp lệ', 'TC_SEARCH_01, 02, 03, 04, 05, 06, 10',
  'Ô tìm kiếm ở header',
  'Tệp du_lieu/tu_khoa_tim_kiem.csv (từ khóa → sách mong đợi):|hobbit → The Hobbit|HoBBiT → The Hobbit|"   hobbit   " → The Hobbit|Bạch Dạ Hành → Bạch Dạ Hành|Ghi trong tests/test_search.py: Sapiens, Tolkien, hob',
  'Viết sẵn trong tệp CSV và kịch bản; sửa CSV để thêm bộ từ khóa mới', 'Không', KHONG_DON, 'Không'),
 ('DL-05', 'Từ khóa tìm kiếm không hợp lệ / tấn công', 'TC_SEARCH_07, 08, 09, 11',
  'Ô tìm kiếm ở header',
  'Không tồn tại: zzqqxxkhongtontai|Rỗng: ""|XSS: <img src=x onerror=alert(1)>|SQL / ký tự đặc biệt: \' OR 1=1 -- %_&',
  'Viết sẵn trong tests/test_search.py', 'Không', 'Không cần dọn vì tìm kiếm không ghi dữ liệu', 'Không'),
 ('DL-06', 'Danh mục sách và số sách mong đợi', 'TC_FILTER_01, TC_FILTER_02, TC_API_08',
  'Trang /books?category=...; khu Danh mục sách ở trang chủ; API /api/books',
  'Danh mục: horror, fantasy, mystery; danh mục "Giả Tưởng" ở trang chủ.|Số sách mong đợi của mỗi danh mục: đếm từ /api/books lúc chạy',
  'Slug viết sẵn trong kịch bản; số lượng tính lúc chạy', 'Không', KHONG_DON, 'Không'),
 ('DL-07', 'Thông tin đăng nhập sai', 'TC_AUTH_04, 05, 06, 07, TC_API_09, TC_API_10',
  'Popup Đăng nhập; API POST /api/auth/login',
  'Rỗng: email "" và mật khẩu ""|Sai định dạng: email-sai-dinh-dang / Matkhau123|Không tồn tại: khongtontai_autotest@example.com / SaiMatKhau123|SQL Injection: admin@sahafa.com / \' OR \'1\'=\'1\' --|Thiếu trường: body {}',
  'Viết sẵn trong tests/test_auth.py và tests/test_api.py; email dùng tên miền example.com (không có thật)',
  'Không', 'Không cần dọn vì đăng nhập sai không tạo dữ liệu', 'Không'),
 ('DL-08', 'Dữ liệu form đăng ký', 'TC_AUTH_08, 09, 10',
  'Popup Đăng nhập > tab Đăng ký',
  'Họ tên: "Nguyễn Văn Test" hoặc ""|Email: "abc" hoặc autotest_<thời điểm chạy>@example.com|Mật khẩu: "Matkhau123" hoặc "123"',
  'Sinh lúc chạy (email gắn thời điểm để không trùng)', 'Không',
  'Không cần dọn: request /api/auth/register bị chặn bằng Chrome DevTools Protocol nên không có tài khoản nào được tạo', 'Không'),
 ('DL-09', 'Tài khoản test hợp lệ', 'TC_AUTH_11',
  'Popup Đăng nhập',
  'Email và mật khẩu của một tài khoản khách hàng dành riêng cho kiểm thử, đặt qua biến môi trường TEST_EMAIL và TEST_PASSWORD. Không ghi trong mã nguồn, báo cáo hay hồ sơ này',
  'Nhóm đăng ký sẵn một tài khoản thường (không dùng tài khoản quản trị), rồi đặt biến môi trường trước khi chạy pytest',
  'Không', 'Không cần dọn vì kịch bản chỉ đăng nhập. Xoá biến môi trường sau khi chạy', 'Có – đã ẩn danh'),
 ('DL-10', 'Danh sách đường dẫn trang', 'TC_NAV_01, TC_NAV_02, TC_RESP_01',
  'Thanh địa chỉ trình duyệt',
  '11 trang tĩnh: /about, /blog, /flash-sale, /gift-card, /trending, /new-arrivals, /suggestions, /policy/dieu-khoan-su-dung, /policy/chinh-sach-bao-mat, /policy/bao-mat-thanh-toan, /store-system|Trang không tồn tại: /trang-khong-ton-tai-xyz|Giao diện điện thoại: /, /books/the-hobbit, /books?search=hobbit, /cart',
  'Viết sẵn trong tests/test_pages.py và tests/test_responsive.py', 'Không', KHONG_DON, 'Không'),
 ('DL-11', 'Dữ liệu tham chiếu lấy từ API lúc chạy', 'TC_HOME_04, 05, 11, TC_API_01 đến 05, TC_API_11, 12, TC_DETAIL_10',
  'API /api/books, /api/books/genres, /api/books/flash-sale',
  '4 sách bán chạy nhất (sort=total_sold), danh sách Flash Sale (giá, giá gốc, % giảm), danh sách thể loại, toàn bộ sách (limit=1000)',
  'Không cố định: đọc dữ liệu thật mỗi lần chạy nên kịch bản vẫn đúng khi cửa hàng đổi sách', 'Không', KHONG_DON, 'Không'),
 ('DL-12', 'Cấu hình trình duyệt', 'Tất cả ca giao diện; TC_RESP_01, 02 dùng cấu hình điện thoại',
  'conftest.py',
  'Máy tính: Chrome, cửa sổ 1366x768, ngôn ngữ vi-VN, chạy ẩn (thêm --headed để xem).|Điện thoại: giả lập Pixel 7, 412x915',
  'Khai báo trong conftest.py; trình điều khiển Chrome do Selenium Manager tự tải', 'Không', KHONG_DON, 'Không'),
]

# Thủ tục kiểm thử (sheet 09): thứ tự chạy một lượt. Bước 3 đến 9 đúng thứ tự pytest chạy (theo tên tệp).
# (bước, nhóm ca, mã ca, việc trước bước, dữ liệu, phút, cách chạy, việc dọn, ghi chú)
TD = 'Tự động'
DON_KHONG = 'Không cần dọn (chỉ đọc dữ liệu)'
PROCEDURE = [
 (1, 'Chuẩn bị môi trường', '—',
  'Cài Python 3.10+ và Chrome. Mở terminal tại thư mục kichban_tu_dong, chạy: pip install -r requirements.txt',
  '—', 5, 'Chạy tay', '—', 'Chỉ làm ở lần chạy đầu tiên trên một máy'),
 (2, 'Kiểm tra nhanh website còn hoạt động (smoke test)', 'TC_HOME_01, TC_API_01',
  'Có mạng tới sahafa.dungcan.id.vn. Lệnh: pytest -m smoke',
  'DL-11, DL-12', 0.5, TD, DON_KHONG, 'Không đạt bước này thì dừng cả lượt (website hoặc API đang lỗi)'),
 (3, 'API sách và đăng nhập (KBA-05)', 'TC_API_01 đến TC_API_12',
  'Lệnh: pytest tests/test_api.py',
  'DL-07, DL-11', 0.5, TD, 'Không cần dọn (đăng nhập sai không tạo dữ liệu)',
  'Bước 2 đến bước 10 chạy tự động bằng một lệnh: python chay_kiem_thu.py (kiểm tra nhanh, 3 lượt, điền hồ sơ, đánh giá tiêu chuẩn hoàn thành). Chạy riêng một kịch bản: pytest -m KB04'),
 (4, 'Đăng nhập, đăng ký (KBA-04)', 'TC_AUTH_01 đến TC_AUTH_11',
  'Đặt biến môi trường TEST_EMAIL, TEST_PASSWORD (nếu không có, TC_AUTH_11 bị bỏ qua). Lệnh: pytest tests/test_auth.py',
  'DL-07, DL-08, DL-09', 0.5, TD, 'Xoá biến môi trường TEST_EMAIL, TEST_PASSWORD (hoặc đóng terminal)',
  'Request đăng ký bị chặn tự động nên không tạo tài khoản rác'),
 (5, 'Chi tiết sách, số lượng, giỏ hàng khi chưa đăng nhập (KBA-03)', 'TC_DETAIL_01 đến TC_DETAIL_10, TC_CART_01 đến TC_CART_04',
  'Lệnh: pytest tests/test_book_detail.py',
  'DL-01, DL-02, DL-03', 0.5, TD, DON_KHONG, 'Chưa đăng nhập nên không thêm được gì vào giỏ hàng thật'),
 (6, 'Trang chủ (KBA-01)', 'TC_HOME_01 đến TC_HOME_11',
  'Lệnh: pytest tests/test_home.py',
  'DL-01, DL-11, DL-12', 0.5, TD, DON_KHONG, 'TC_HOME_10 đo thời gian tải, nên chạy khi mạng ổn định'),
 (7, 'Trang tĩnh và trang 404 (KBA-06)', 'TC_NAV_01 đến TC_NAV_03',
  'Lệnh: pytest tests/test_pages.py',
  'DL-10', 0.5, TD, DON_KHONG, None),
 (8, 'Giao diện điện thoại (KBA-07)', 'TC_RESP_01, TC_RESP_02',
  'Lệnh: pytest tests/test_responsive.py',
  'DL-10, DL-12', 0.5, TD, DON_KHONG, 'Giả lập Pixel 7 (412x915) bằng Chrome'),
 (9, 'Tìm kiếm và lọc danh mục (KBA-02)', 'TC_SEARCH_01 đến TC_SEARCH_11, TC_FILTER_01, TC_FILTER_02',
  'Lệnh: pytest tests/test_search.py',
  'DL-04, DL-05, DL-06', 0.5, TD, DON_KHONG, None),
 (10, 'Tổng hợp kết quả và cập nhật hồ sơ', '—',
  'Đã chạy đủ 3 lượt (có các tệp bao_cao/junit_lan1.xml đến junit_lan3.xml). Đóng file Excel hồ sơ. Lệnh: python chay_kiem_thu.py --chi-danh-gia',
  '—', 1, 'Vừa tay vừa tự động', '—',
  'Tự điền hồ sơ, tạo run_log.md và in kết quả 5 tiêu chuẩn hoàn thành (kế hoạch, mục 12). Mở bao_cao/report.html xem ảnh chụp các ca không đạt rồi ghi nhận lỗi mới nếu có'),
]

# Kế hoạch kiểm thử (sheet 04, cột B dòng 4..18). None = để nhóm tự điền. Dấu | = xuống dòng.
PLAN = [
 'Trả lời hai câu hỏi: (1) Các chức năng dành cho khách chưa đăng nhập của Sahafa (xem trang chủ, tìm kiếm, lọc danh mục, xem chi tiết sách, đăng nhập/đăng ký, API sách) có hoạt động đúng, có chống được dữ liệu nhập sai hoặc độc hại, và cho kết quả giống nhau qua nhiều lần chạy không? (2) Bộ kịch bản tự động có đủ tin cậy để dùng làm kiểm thử hồi quy sau mỗi lần cập nhật website không?',
 'Yêu cầu YC-01 đến YC-40 ở sheet 03, gom theo kịch bản ở sheet 05:|KB-01 đến KB-03: trang chủ (hiển thị, Top bán chạy, Flash Sale, chất lượng tải trang)|KB-04, KB-05: tìm kiếm|KB-06: duyệt danh mục|KB-07, KB-08: chi tiết sách, số lượng mua|KB-09: giỏ hàng, mua ngay, thanh toán khi CHƯA đăng nhập|KB-10, KB-11: đăng nhập, đăng ký (kiểm thử âm, XSS, SQL Injection)|KB-12, KB-13: API sách và đăng nhập|KB-14: trang tĩnh, trang 404|KB-15: giao diện điện thoại',
 'Các chức năng cần đăng nhập (thêm/sửa giỏ hàng, đặt hàng, thanh toán, lịch sử đơn, thông tin tài khoản, quên mật khẩu, đăng ký thành công): chưa có tài khoản test riêng, và website là bản đang chạy thật nên không tạo đơn hàng hay tài khoản rác.|Trang quản trị (admin): đăng nhập quyền quản trị trên hệ thống thật có rủi ro làm hỏng dữ liệu.|Chatbot, thông báo: ngoài phạm vi đề tài.|Firefox, Safari, Edge: chỉ kiểm trên Chrome.|Kiểm thử tải, kiểm thử bảo mật chuyên sâu: không có công cụ và không được phép tạo tải lớn lên hệ thống thật.|Kiểm thử hộp trắng trên bộ hàm: nhóm không thực hiện.',
 'Kiểm thử hệ thống (đầu cuối qua giao diện), kiểm thử chức năng, kiểm thử tích hợp ở tầng API, kiểm thử hồi quy (chạy lại toàn bộ 3 lượt liên tiếp). Không áp dụng mức đơn vị vì không làm phần hộp trắng.',
 'Lớp tương đương và giá trị biên (sheet 06, PT-01 đến PT-13); bảng quyết định (KB-09: mua hàng khi chưa đăng nhập); chuyển trạng thái (KB-07: còn hàng / hết hàng); đoán lỗi (XSS, SQL Injection, ảnh lỗi, lỗi JavaScript, giá 0đ); kiểm thử khám phá (KB-01, KB-15).',
 'Không thực hiện.',
 'Hệ thống: bản triển khai tại https://sahafa.dungcan.id.vn (ngày 08/12/2026); không có môi trường staging riêng.|Máy chạy: Windows 11, Python 3.13, Chrome 158, cửa sổ 1366x768, ngôn ngữ vi-VN, chạy ẩn; một Chrome dùng chung cho cả lượt, dọn sạch cookie/storage trước mỗi test.|Điện thoại: Chrome giả lập Pixel 7 (412x915).',
 'Không tạo dữ liệu mới: kịch bản chỉ đọc dữ liệu có sẵn. Dữ liệu nhập viết sẵn trong kịch bản và tệp du_lieu/tu_khoa_tim_kiem.csv; giá trị mong đợi (số sách, Top bán chạy, tồn kho) lấy từ API lúc chạy. Tài khoản test đặt qua biến môi trường. Request đăng ký bị chặn nên không tạo tài khoản rác. Chi tiết ở sheet 08.',
 'Chạy tự động: Selenium 4.51 + pytest 9.1 (Python), requests (gọi API), Chrome DevTools Protocol (chặn request).|Báo cáo: pytest-html 4.2 (report.html có ảnh chụp ca lỗi), JUnit XML, run_log.md.|Điền hồ sơ: fill_excel.py (openpyxl).|Quản lý lỗi: sheet 11 và BUG_REPORT.md.|Soạn mã: VS Code. Độ phủ mã: không dùng (không làm hộp trắng).',
 'Website và API trả về bình thường (bước 2 ở sheet 09 đạt); đã cài đủ thư viện (pip install -r requirements.txt) và có Chrome; sheet 05 đến 08 đã viết xong; nếu muốn chạy TC_AUTH_11 thì đã đặt TEST_EMAIL, TEST_PASSWORD.',
 'Tạm dừng khi (conftest.py tự kiểm website và API trước mỗi lượt, lỗi thì dừng với mã thoát 3): bước kiểm tra nhanh không đạt (website hoặc API không phản hồi, lỗi 5xx hàng loạt); mạng chập chờn làm nhiều ca hết thời gian chờ; website đổi giao diện làm nhiều ca hỏng cùng lúc.|Chạy lại khi: website trả về bình thường, hoặc đã cập nhật locators.py theo giao diện mới. Luôn chạy lại cả lượt, không chạy lẻ ca.',
 'Đủ cả 5 điều kiện: (1) 100% ca kiểm thử (66 ca, 82 test) đã chạy đủ 3 lượt liên tiếp; (2) mọi ca ưu tiên Cao đã chạy; (3) không có ca nào lúc đạt lúc không qua 3 lượt; (4) mọi ca không đạt đã được xác nhận là lỗi thật và ghi ở sheet 11, hoặc là lỗi kịch bản đã sửa; (5) có report.html và run_log.md làm bằng chứng.|Hiện trạng: đạt (1), (3), (4), (5). Chưa đạt (2): TC_AUTH_11 (ưu tiên Cao) đang bỏ qua vì chưa có tài khoản test.',
 None,
 'Website là bản chạy thật, dữ liệu thay đổi theo thời gian: lấy giá trị mong đợi từ API lúc chạy thay vì ghi cứng.|Giao diện thay đổi làm hỏng kịch bản: tập trung locator ở một tệp locators.py (mô hình Page Object).|Mạng chậm, trang tải không đều: chỉ dùng chờ tường minh (WebDriverWait), không dùng time.sleep; chạy 3 lượt để phát hiện ca không ổn định.|Vô tình tạo dữ liệu rác: chặn request đăng ký, không đăng nhập, không đặt hàng.|Ca kiểm thử "đạt giả" (kịch bản sai nhưng vẫn đạt): kiểm tra ngược bằng cách cho kịch bản chạy với trường hợp chắc chắn sai (đã phát hiện và sửa TC_CART_04).',
 'Hồ sơ kiểm thử INT1401_Nhom08_HoSoKiemThu.xlsx; thư mục kichban_tu_dong (mã nguồn kịch bản, requirements.txt, README); bao_cao/report.html kèm ảnh chụp ca lỗi; run_log.md (3 lượt chạy); BUG_REPORT.md (9 lỗi). Đối chiếu sheet 16.',
]

# Đặc tả yêu cầu (sheet 03), dựng lại từ khám phá hệ thống.
# (mã YC, cụm, loại, phát biểu, luật nghiệp vụ, cách nhóm biết, mức tin cậy, ưu tiên, các TC, điểm nghi vấn)
QS = 'Quan sát trực tiếp trên website'
KC, SR, PD, TL = 'Đã kiểm chứng', 'Suy ra từ hành vi', 'Phỏng đoán', 'Có tài liệu'
XN = 'Cần chủ hệ thống xác nhận trước khi coi lỗi liên quan là lỗi chắc chắn'
REQS = [
 ('YC-01', 'Trang chủ', 'Giao diện', 'Trang chủ tải được, tiêu đề tab trình duyệt là "SAHAFA - BOOK STORE".', None, QS, KC, 'Cao', ['TC_HOME_01'], None),
 ('YC-02', 'Trang chủ', 'Giao diện', 'Header luôn có logo, ô tìm kiếm, icon giỏ hàng và icon tài khoản.', 'Bấm logo ở bất kỳ trang nào thì quay về trang chủ "/".', QS, KC, 'Cao', ['TC_HOME_02', 'TC_HOME_06'], None),
 ('YC-03', 'Trang chủ', 'Giao diện', 'Trang chủ hiển thị đủ các khu vực: Top Bán Chạy Nhất, Flash Sale, Danh mục sách, Xu hướng mua sắm, Sách mới tuyển chọn, Gợi ý cho bạn.', None, QS, KC, 'Trung bình', ['TC_HOME_03'], None),
 ('YC-04', 'Trang chủ', 'Luật nghiệp vụ', 'Khu "Top Bán Chạy Nhất" hiển thị 4 sách có lượt bán cao nhất.', 'Sắp xếp giảm dần theo lượt bán (total_sold).', 'Suy ra từ tên khu vực; đối chiếu với API /api/books?sort=total_sold&order=DESC', SR, 'Trung bình', ['TC_HOME_04', 'TC_API_03'], None),
 ('YC-05', 'Trang chủ', 'Chức năng', 'Bấm vào thẻ sách thì mở trang chi tiết của đúng sách đó (/books/<slug>).', None, QS, KC, 'Cao', ['TC_HOME_05'], None),
 ('YC-06', 'Flash Sale', 'Chức năng', 'Khu Flash Sale có đồng hồ "Kết thúc trong" đếm ngược theo thời gian thực.', None, QS, KC, 'Thấp', ['TC_HOME_07'], None),
 ('YC-07', 'Flash Sale', 'Luật nghiệp vụ', 'Nhãn % giảm của sách Flash Sale phải đúng với mức giảm thật.', '% giảm = (1 − giá bán / giá gốc) × 100, làm tròn; cho phép lệch tối đa 1 điểm %. Giá bán không lớn hơn giá gốc.', 'Suy ra: nhãn % đặt cạnh giá gốc gạch ngang và giá bán; đối chiếu API /api/books/flash-sale', SR, 'Cao', ['TC_HOME_11', 'TC_API_11'], 'Ngưỡng lệch 1% do nhóm đặt để chấp nhận làm tròn'),
 ('YC-08', 'Tìm kiếm', 'Chức năng', 'Nhập từ khóa rồi nhấn Enter hoặc bấm nút kính lúp thì chuyển tới trang kết quả và hiện "Tìm thấy N cuốn sách".', 'URL kết quả có dạng /books?search=<từ khóa>.', QS, KC, 'Cao', ['TC_SEARCH_01', 'TC_SEARCH_02'], None),
 ('YC-09', 'Tìm kiếm', 'Chức năng', 'Tìm được sách theo tên tác giả.', None, 'Chữ gợi ý trong ô tìm kiếm ghi "Tìm kiếm sách, tác giả..."', SR, 'Cao', ['TC_SEARCH_03'], None),
 ('YC-10', 'Tìm kiếm', 'Luật nghiệp vụ', 'Tìm kiếm không phân biệt chữ hoa/thường và hỗ trợ tiếng Việt có dấu.', None, QS, KC, 'Trung bình', ['TC_SEARCH_04', 'TC_SEARCH_06'], None),
 ('YC-11', 'Tìm kiếm', 'Luật nghiệp vụ', 'Khoảng trắng thừa ở đầu và cuối từ khóa được bỏ qua.', '"   hobbit   " cho kết quả giống "hobbit".', 'Suy ra: người dùng không nhìn thấy khoảng trắng thừa nên kỳ vọng kết quả như nhau', SR, 'Trung bình', ['TC_SEARCH_05'], XN + ' (BUG-07)'),
 ('YC-12', 'Tìm kiếm', 'Chức năng', 'Từ khóa không khớp sách nào thì hiện "Tìm thấy 0 cuốn sách", "Không tìm thấy sách hoặc tác giả nào phù hợp." và nút "Về trang chủ".', None, QS, KC, 'Trung bình', ['TC_SEARCH_07'], None),
 ('YC-13', 'Tìm kiếm', 'Chức năng', 'Ô tìm kiếm để trống thì không thực hiện tìm kiếm.', None, QS, KC, 'Thấp', ['TC_SEARCH_08'], None),
 ('YC-14', 'Tìm kiếm', 'Chức năng', 'Khi đang gõ, danh sách gợi ý hiện các sách phù hợp ngay dưới ô tìm kiếm.', None, QS, KC, 'Thấp', ['TC_SEARCH_10'], None),
 ('YC-15', 'Tìm kiếm', 'Bảo mật và phân quyền', 'Từ khóa chứa mã HTML/JavaScript, ký tự đặc biệt hoặc câu lệnh SQL được xử lý như chữ thường.', 'Không thực thi script (không có alert), không gây lỗi máy chủ.', 'Khuyến nghị OWASP Top 10 (A03: Injection, XSS)', TL, 'Cao', ['TC_SEARCH_09', 'TC_SEARCH_11'], None),
 ('YC-16', 'Danh mục', 'Chức năng', 'Mở /books?category=<slug> hoặc bấm một danh mục ở trang chủ thì hiện đúng các sách thuộc danh mục đó.', 'Số sách hiển thị bằng số sách có genre_slug tương ứng trong /api/books.', 'Quan sát: khu Danh mục sách ở trang chủ dẫn tới /books?category=...', SR, 'Cao', ['TC_FILTER_01', 'TC_FILTER_02'], None),
 ('YC-17', 'API', 'Chức năng', 'API lọc theo danh mục (/api/books?category=<slug>) trả về 200; API /api/books/genres trả danh sách thể loại không trùng slug.', None, 'Đọc các request mạng mà website gửi đi', SR, 'Cao', ['TC_API_05', 'TC_API_08'], None),
 ('YC-18', 'Chi tiết sách', 'Chức năng', 'Trang chi tiết hiện đúng tên, giá, tác giả, nhà xuất bản, mô tả và số đã bán của sách.', None, 'Đối chiếu giao diện với API /api/books/<slug>', KC, 'Cao', ['TC_DETAIL_01', 'TC_API_06'], None),
 ('YC-19', 'Chi tiết sách', 'Luật nghiệp vụ', 'Trạng thái mua phụ thuộc tồn kho.', 'Tồn kho > 0: hiện "Còn hàng", nút "Thêm vào giỏ" và "Mua Ngay" bật. Tồn kho = 0: hiện "Hết hàng", hai nút bị khóa.', 'Quan sát sách the-hobbit (còn hàng) và sach-het (hết hàng)', KC, 'Cao', ['TC_DETAIL_02', 'TC_DETAIL_03'], None),
 ('YC-20', 'Chi tiết sách', 'Luật nghiệp vụ', 'Số lượng mua chỉnh bằng nút + / -, nhỏ nhất là 1, lớn nhất bằng số tồn kho.', 'Ô số lượng không cho nhập tay.', 'Quan sát: ô số lượng chỉ đọc, nút "-" dừng ở 1. Giới hạn trên = tồn kho là suy luận (không bán quá số đang có)', SR, 'Cao', ['TC_DETAIL_04', 'TC_DETAIL_05', 'TC_DETAIL_06', 'TC_DETAIL_07'], XN + ' (BUG-05)'),
 ('YC-21', 'Chi tiết sách', 'Chức năng', 'Đường dẫn sách không tồn tại thì hiện "Không tìm thấy sách này." và nút "Quay lại trang chủ".', 'API /api/books/<slug> trả 404.', QS, KC, 'Trung bình', ['TC_DETAIL_08', 'TC_API_07'], None),
 ('YC-22', 'Chi tiết sách', 'Giao diện', 'Breadcrumb "Trang chủ" ở trang chi tiết đưa về trang chủ.', None, QS, KC, 'Thấp', ['TC_DETAIL_09'], None),
 ('YC-23', 'Dữ liệu sách', 'Luật nghiệp vụ', 'Mọi sách đang bán có giá lớn hơn 0.', None, 'Suy ra: cửa hàng bán sách, không có sách miễn phí', SR, 'Thấp', ['TC_DETAIL_10'], 'Sách "sach-het" có thể là dữ liệu thử của người phát triển (BUG-08)'),
 ('YC-24', 'Giỏ hàng', 'Bảo mật và phân quyền', 'Khách chưa đăng nhập bấm "Thêm vào giỏ" thì được yêu cầu đăng nhập; sách không vào giỏ.', None, 'Quan sát thông báo hiện ra', KC, 'Cao', ['TC_CART_01'], None),
 ('YC-25', 'Thanh toán', 'Bảo mật và phân quyền', 'Khách chưa đăng nhập không vào được trang thanh toán, dù bấm "Mua Ngay" hay gõ thẳng /checkout.', 'Phải đăng nhập trước khi thanh toán.', 'Suy ra: "Thêm vào giỏ" đã bắt đăng nhập nên luồng mua hàng yêu cầu tài khoản', SR, 'Cao', ['TC_CART_02', 'TC_CART_04'], 'Cần xác nhận website có cho mua không cần tài khoản hay không (BUG-01, BUG-02)'),
 ('YC-26', 'Giỏ hàng', 'Giao diện', 'Giỏ hàng khi chưa đăng nhập hiện "Giỏ hàng của bạn đang trống." và nút "Mua Sắm Ngay".', None, QS, KC, 'Trung bình', ['TC_CART_03'], None),
 ('YC-27', 'Tài khoản', 'Chức năng', 'Từ icon tài khoản ở header mở được popup Đăng nhập; trong popup chuyển được sang tab Đăng ký (Họ tên, Email, Mật khẩu).', 'Nút "Hiện" cho xem mật khẩu đang gõ.', QS, KC, 'Cao', ['TC_AUTH_01', 'TC_AUTH_02', 'TC_AUTH_03'], None),
 ('YC-28', 'Tài khoản', 'Chức năng', 'Đăng nhập đúng email và mật khẩu thì đăng nhập thành công và popup đóng lại.', None, 'Suy ra từ chức năng đăng nhập', SR, 'Cao', ['TC_AUTH_11'], 'Chưa kiểm chứng vì nhóm chưa có tài khoản test'),
 ('YC-29', 'Tài khoản', 'Luật nghiệp vụ', 'Email và mật khẩu đăng nhập là bắt buộc; email phải đúng định dạng.', 'Form sai không được gửi lên máy chủ.', 'Quan sát thông báo của trình duyệt khi bấm Đăng nhập', KC, 'Cao', ['TC_AUTH_04', 'TC_AUTH_05'], None),
 ('YC-30', 'Tài khoản', 'Bảo mật và phân quyền', 'Sai email hoặc mật khẩu thì báo "Email hoặc mật khẩu không đúng" và không đăng nhập.', 'API /api/auth/login trả 400/401 kèm thông báo; thiếu trường trả 4xx, không 5xx.', QS, KC, 'Cao', ['TC_AUTH_06', 'TC_API_09', 'TC_API_10'], None),
 ('YC-31', 'Tài khoản', 'Bảo mật và phân quyền', 'Form đăng nhập không bị tấn công SQL Injection.', 'Chuỗi \' OR \'1\'=\'1\' -- không đăng nhập được và không gây lỗi 5xx.', 'Khuyến nghị OWASP Top 10 (A03: Injection)', TL, 'Cao', ['TC_AUTH_07'], None),
 ('YC-32', 'Tài khoản', 'Luật nghiệp vụ', 'Đăng ký cần họ tên, email đúng định dạng và mật khẩu tối thiểu 8 ký tự.', 'Thiếu hoặc sai một trường thì form không gửi đi.', 'Chữ gợi ý "Tối thiểu 8 ký tự..." trong ô mật khẩu; quan sát form', SR, 'Trung bình', ['TC_AUTH_08', 'TC_AUTH_09', 'TC_AUTH_10'], 'Chưa kiểm biên 7 và 8 ký tự'),
 ('YC-33', 'Tài khoản', 'Giao diện', 'Link "Điều khoản sử dụng" và "Chính sách bảo mật" trong popup dẫn tới trang chính sách tương ứng.', None, 'Suy ra: website có sẵn các trang /policy/...', SR, 'Thấp', ['TC_NAV_03'], None),
 ('YC-34', 'Trang thông tin', 'Chức năng', 'Các trang tĩnh (giới thiệu, blog, flash sale, thẻ quà tặng, xu hướng, sách mới, gợi ý, 3 trang chính sách, hệ thống cửa hàng) mở được và có nội dung.', None, 'Quan sát các link ở footer và menu', KC, 'Trung bình', ['TC_NAV_01'], None),
 ('YC-35', 'Toàn hệ thống', 'Chức năng', 'Đường dẫn không tồn tại hiện trang 404 "Trang không tìm thấy" và nút "Về trang chủ".', None, QS, KC, 'Trung bình', ['TC_NAV_02'], None),
 ('YC-36', 'API', 'Chức năng', 'GET /api/books trả 200 với danh sách sách (book_id, book_title, book_slug).', 'Tham số limit giới hạn số bản ghi; search lọc theo tên; sort và order sắp xếp.', 'Đọc các request mạng mà website gửi đi', SR, 'Trung bình', ['TC_API_01', 'TC_API_02', 'TC_API_03', 'TC_API_04'], None),
 ('YC-37', 'Toàn hệ thống', 'Phi chức năng', 'Trang chủ đạt DOMContentLoaded dưới 5 giây.', 'Đo bằng Navigation Timing của Chrome, mạng gia đình, mỗi lượt chạy đo 1 lần.', 'Nhóm tự đặt ngưỡng', PD, 'Trung bình', ['TC_HOME_10'], 'Website không công bố ngưỡng hiệu năng'),
 ('YC-38', 'API', 'Phi chức năng', 'API /api/books?limit=10 phản hồi dưới 2 giây.', 'Tính từ lúc gửi request đến lúc nhận đủ phản hồi.', 'Nhóm tự đặt ngưỡng', PD, 'Trung bình', ['TC_API_12'], 'Website không công bố ngưỡng hiệu năng'),
 ('YC-39', 'Toàn hệ thống', 'Phi chức năng', 'Trang chủ không có ảnh lỗi và không có lỗi JavaScript trên console.', 'Ảnh lỗi là ảnh có naturalWidth = 0 sau khi tải.', QS, SR, 'Trung bình', ['TC_HOME_08', 'TC_HOME_09'], None),
 ('YC-40', 'Toàn hệ thống', 'Phi chức năng', 'Trên màn hình điện thoại rộng 412 px, trang không bị tràn ngang và vẫn tìm kiếm được.', 'Chiều rộng nội dung (scrollWidth) không lớn hơn chiều rộng màn hình.', QS, SR, 'Trung bình', ['TC_RESP_01', 'TC_RESP_02'], None),
]
YC_OF = {}
for _r in REQS:
    for _tc in _r[8]:
        YC_OF.setdefault(_tc, []).append(_r[0])


def ycs(tcs):
    """Các mã YC của một nhóm TC, theo thứ tự, không trùng."""
    out = []
    for tc in tcs:
        for y in YC_OF.get(tc, []):
            if y not in out:
                out.append(y)
    return ', '.join(sorted(out))

BUGS = [
 ('BUG-01', 'TC_CART_02', '"Mua Ngay" khi chưa đăng nhập vẫn chuyển sang trang thanh toán', NL, '1. Mở /books/the-hobbit|2. Bấm "Mua Ngay"',
  'Hiện alert "Vui lòng đăng nhập để mua sắm!" nhưng sau đó vẫn chuyển sang /checkout, hiện form ĐỊA CHỈ GIAO HÀNG',
  'Ở lại trang sách hoặc mở popup đăng nhập. Căn cứ: chính thông báo của hệ thống yêu cầu đăng nhập trước khi mua; nút "Thêm vào giỏ" cùng trang cũng chặn đúng', 'Cao', 'Cao'),
 ('BUG-02', 'TC_CART_04', 'Mở thẳng /checkout khi chưa đăng nhập vẫn vào được trang thanh toán', NL, '1. Gõ trực tiếp https://sahafa.dungcan.id.vn/checkout',
  'Trang thanh toán hiển thị đầy đủ form ĐỊA CHỈ GIAO HÀNG (họ tên, số điện thoại, tỉnh/thành...)',
  'Chuyển hướng về đăng nhập. Căn cứ: thanh toán là chức năng cần tài khoản (hệ thống yêu cầu đăng nhập để mua sắm)', 'Cao', 'Cao'),
 ('BUG-03', 'TC_FILTER_01, TC_FILTER_02, TC_API_08', 'Lọc sách theo danh mục không hoạt động; API lọc danh mục trả lỗi 500', NL,
  '1. Ở trang chủ click danh mục "Giả Tưởng" (hoặc mở /books?category=fantasy)|2. Gọi GET /api/books?category=horror',
  'Trang hiện "Tìm thấy 0 cuốn sách phù hợp" dù có sách Fantasy (The Hobbit...). API trả HTTP 500 {"success":false,"message":"Lỗi máy chủ"}',
  'Hiện đúng các sách của danh mục (VD fantasy có The Hobbit, The Silmarillion...). Căn cứ: dữ liệu /api/books có genre_slug tương ứng; menu Danh mục sách dẫn tới các link này', 'Nghiêm trọng', 'Cao'),
 ('BUG-04', 'TC_SEARCH_03', 'Tìm kiếm theo tên tác giả không trả kết quả', NL, '1. Nhập "Tolkien" vào ô tìm kiếm|2. Nhấn Enter',
  '"Tìm thấy 0 cuốn sách phù hợp"',
  'Hiện các sách của Tolkien (The Hobbit, The Lord of the Rings...). Căn cứ: placeholder ô tìm kiếm ghi "Tìm kiếm sách, tác giả, thể loại"; thông báo rỗng cũng nhắc tới "sách hoặc tác giả"', 'Cao', 'Cao'),
 ('BUG-05', 'TC_DETAIL_06', 'Nút "+" cho chọn số lượng vượt quá tồn kho', NL, '1. Mở sách có tồn kho 9 (lấy từ API, trường stock_quantity)|2. Bấm "+" 12 lần',
  'Ô số lượng hiện 13, lớn hơn tồn kho 9',
  'Số lượng dừng ở 9. Căn cứ: stock_quantity do API trả về; không thể bán quá số đang có', 'Trung bình', 'Trung bình'),
 ('BUG-06', 'TC_HOME_11', 'Nhãn Flash Sale ghi -25% nhưng mức giảm thực tế là 20%', H, '1. Xem khu Flash Sale trên trang chủ|2. So giá bán với giá gốc của từng sách',
  '8 sách ghi -25% nhưng giảm thực tế 20%, VD Bạch Dạ Hành 165.000đ / 206.000đ, Misery 190.000đ / 238.000đ',
  'Nhãn % đúng bằng (1 - giá bán / giá gốc). Căn cứ: thông tin khuyến mãi phải chính xác với giá', 'Trung bình', 'Trung bình'),
 ('BUG-07', 'TC_SEARCH_05', 'Tìm kiếm không bỏ khoảng trắng thừa ở đầu/cuối từ khóa', H, '1. Nhập "   hobbit   " (3 khoảng trắng hai đầu)|2. Nhấn Enter',
  '"Tìm thấy 0 cuốn sách phù hợp"',
  'Kết quả giống khi nhập "hobbit" (1 sách The Hobbit). Căn cứ: khoảng trắng thừa thường do người dùng gõ nhầm/dán', 'Thấp', 'Trung bình'),
 ('BUG-08', 'TC_DETAIL_10', 'Sách "Sách hết" (sach-het) có giá 0đ', API, '1. Gọi GET /api/books?limit=1000|2. Tìm sách có slug sach-het',
  'price = 0, trang chi tiết hiện "0 đ"',
  'Giá > 0. Căn cứ: sách bán phải có giá; cần kiểm tra ràng buộc khi nhập dữ liệu', 'Thấp', 'Thấp'),
 ('BUG-09', 'TC_NAV_03', 'Link "Điều khoản sử dụng" và "Chính sách bảo mật" trong popup đăng nhập không dẫn đi đâu', POP, '1. Mở popup đăng nhập|2. Bấm "Điều khoản sử dụng"',
  'href="#", không mở trang chính sách',
  'Mở /policy/dieu-khoan-su-dung và /policy/chinh-sach-bao-mat (các trang này đã có). Căn cứ: câu "Bằng việc tiếp tục, bạn đồng ý với..." cần dẫn tới nội dung để đọc', 'Thấp', 'Thấp'),
]


def load_runs():
    """Đọc các tệp bao_cao/junit_lan*.xml do pytest --junitxml tạo ra, mỗi tệp là một lượt chạy."""
    runs = []
    for path in sorted(glob.glob(os.path.join(HERE, 'bao_cao', 'junit_lan*.xml'))):
        root = ET.parse(path).getroot()
        suite = next(root.iter('testsuite'))
        tests = []
        for tc in suite.iter('testcase'):
            status, error = 'passed', ''
            for tag in ('failure', 'error'):
                e = tc.find(tag)
                if e is not None:
                    status, error = 'failed', (e.get('message') or '')
            if tc.find('skipped') is not None:
                status = 'skipped'
            tests.append(dict(title=tc.get('name'), file=tc.get('classname'), status=status,
                              duration=float(tc.get('time') or 0) * 1000, error=error))
        runs.append(dict(path=path, start=suite.get('timestamp'), duration=float(suite.get('time') or 0) * 1000, tests=tests))
    return runs


def match(tests, code):
    """Các test pytest ứng với một mã TC: tên hàm bắt đầu bằng test_<mã> hoặc có [<mã>] trong tham số."""
    key = 'test_' + code.lower() + '_'
    return [t for t in tests if t['title'].startswith(key) or f'[{code}]' in t['title']]


def tidy(ws, first, last, ncols, style_row):
    """Dòng first..last: kiểu ô giống dòng nhập liệu (vàng), xuống dòng trong ô, chiều cao vừa nội dung."""
    from math import ceil
    from openpyxl.styles import Alignment
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.cell_range import MultiCellRange
    for r in range(first, last + 1):
        style_like(ws, style_row, r, ncols)
        lines = 1
        for c in range(1, ncols + 1):
            cell = ws.cell(r, c)
            cell.alignment = Alignment(wrap_text=True, vertical='top', horizontal=cell.alignment.horizontal)
            if cell.value is None:
                continue
            width = ws.column_dimensions[get_column_letter(c)].width or 13
            chars = max(width * 1.05 - 1, 4)
            n = sum(max(1, ceil(len(part) / chars)) for part in str(cell.value).split(chr(10)))
            lines = max(lines, n)
        ws.row_dimensions[r].height = min(15 * lines + 4, 400)
    # kéo các danh sách chọn (data validation) xuống phủ cả dòng mẫu cũ
    for dv in ws.data_validations.dataValidation:
        new = []
        for rng in dv.sqref.ranges:
            if rng.min_row > first and rng.min_row <= first + 5:
                new.append(f'{get_column_letter(rng.min_col)}{first}:{get_column_letter(rng.max_col)}{rng.max_row}')
            else:
                new.append(rng.coord)
        dv.sqref = MultiCellRange(' '.join(new))


def style_like(ws, src_row, dst_row, ncols):
    for c in range(1, ncols + 1):
        s, d = ws.cell(src_row, c), ws.cell(dst_row, c)
        if s.has_style:
            d.font, d.fill, d.border, d.alignment, d.number_format = copy(s.font), copy(s.fill), copy(s.border), copy(s.alignment), s.number_format


import re
ANSI = re.compile(r'\x1b\[[0-9;]*m')


def observed(tc, ts):
    if not ts:
        return 'Không chạy'
    st = {t['status'] for t in ts}
    if st == {'skipped'}:
        return 'Bỏ qua: chưa cấu hình tài khoản test (TEST_EMAIL, TEST_PASSWORD)'
    fails = [t for t in ts if t['status'] not in ('passed', 'skipped')]
    if not fails:
        n = len(ts)
        return 'Đúng như mong đợi' + (f' ở cả {n} trường hợp' if n > 1 else '')
    bug = next((b for b in BUGS if b[0] == tc[10]), None)
    if bug:
        return (f'{len(fails)}/{len(ts)} trường hợp không đạt. ' if len(ts) > 1 else '') + bug[5]
    msg = ANSI.sub('', fails[0]['error']).strip().splitlines()
    msg = ' '.join(l.strip() for l in msg[:4] if l.strip())
    return f'{len(fails)}/{len(ts)} trường hợp không đạt. ' + msg[:400]


def verdict(ts):
    st = {t['status'] for t in ts}
    if not ts: return 'Không chạy được'
    if st == {'skipped'}: return 'Bỏ qua'
    return 'Đạt' if st <= {'passed', 'skipped'} else 'Không đạt'


def main():
    runs = load_runs()
    print('runs:', [(r['path'][-9:], len(r['tests'])) for r in runs])
    wb = openpyxl.load_workbook(SRC)

    # ---- 07_CaKiemThu: dòng 8..77
    ws = wb['07_CaKiemThu']
    assert len(TCS) <= 70
    assert set(KB_OF) == {t[0] for t in TCS}, 'ca kiểm thử chưa thuộc kịch bản nào'
    assert set(YC_OF) == {t[0] for t in TCS}, 'ca kiểm thử chưa phục vụ yêu cầu nào'
    for i, tc in enumerate(TCS):
        r = 6 + i
        code, _, title, kind, pre, data, steps, exp, prio, f, _ = tc
        vals = [code, KB_OF[code], ycs([code]), ', '.join(PT_OF.get(code, [])), title, kind, pre, data, steps.replace('|', chr(10)), exp, 'Không có (chỉ đọc dữ liệu)' if 'register' not in pre else 'Không có (request đăng ký bị chặn)', prio, 'Có', '']
        for c, v in enumerate(vals, 1):
            ws.cell(r, c).value = v if v != '' else None

    tidy(ws, 6, 5 + len(TCS), 14, 77)
    ws.freeze_panes = 'A6'  # bộ mẫu để A82 (khoá 81 dòng đầu) nên không cuộn được

    # ---- 03_DacTaYeuCau_SRS: dòng 5..57 (ghi đè dòng mẫu)
    ws = wb['03_DacTaYeuCau_SRS']
    assert len(REQS) <= 53
    for i, (code, group, kind, text, rule, how, trust, prio, tcs, doubt) in enumerate(REQS):
        for c, v in enumerate([code, group, kind, text, rule, how, trust, prio, None, doubt], 1):
            ws.cell(5 + i, c).value = v
    tidy(ws, 5, 4 + len(REQS), 10, 57)

    # ---- 04_KeHoachKiemThu: cột B dòng 4..18; bảng phiên bản dòng 22
    ws = wb['04_KeHoachKiemThu']
    ws.column_dimensions['B'].width = 80
    for i, text in enumerate(PLAN):
        ws.cell(4 + i, 2).value = text.replace('|', chr(10)) if text else None
    tidy(ws, 4, 18, 3, 4)
    for c, v in enumerate(['1.0', '08/12', None, '—', 'Bản đầu tiên, viết theo bộ kiểm thử tự động Selenium + pytest'], 1):
        ws.cell(22, c).value = v
    for c in range(1, 6):
        ws.cell(23, c).value = None
    tidy(ws, 22, 23, 5, 24)

    # ---- 05_KichBanKiemThu: dòng 5..46 (ghi đè dòng mẫu)
    ws = wb['05_KichBanKiemThu']
    for i, (code, group, name, situation, role, tech, prio, tcs) in enumerate(SCENARIOS):
        r = 5 + i
        for c, v in enumerate([code, group, name, situation, role, ycs(tcs), tech, len(tcs), None, prio, None], 1):
            ws.cell(r, c).value = v
    for r in range(5, 47):  # đếm số ca đã viết ở sheet 07 (giờ bắt đầu từ dòng 6)
        ws.cell(r, 9).value = f'=IF(A{r}="","",COUNTIF(\'07_CaKiemThu\'!$B$6:$B$200,A{r}))'
    tidy(ws, 5, 4 + len(SCENARIOS), 11, 46)

    # ---- 06_LopTuongDuong_Bien: dòng 5..41 (ghi đè dòng mẫu)
    ws = wb['06_LopTuongDuong_Bien']
    for i, (code, cond, domain, ok, bad, bounds, picks, tcs) in enumerate(PARTITIONS):
        vals = [code, ycs(tcs), cond, domain, ok, bad, bounds, picks, ', '.join(tcs), None]
        for c, v in enumerate(vals, 1):
            ws.cell(5 + i, c).value = v.replace('|', chr(10)) if isinstance(v, str) else v
    tidy(ws, 5, 4 + len(PARTITIONS), 10, 41)

    # ---- 08_DuLieuKiemThu: dòng 5..36 (ghi đè dòng mẫu)
    ws = wb['08_DuLieuKiemThu']
    for i, row in enumerate(DATASETS):
        for c, v in enumerate(list(row) + [None], 1):
            ws.cell(5 + i, c).value = v.replace('|', chr(10)) if isinstance(v, str) else v
    tidy(ws, 5, 4 + len(DATASETS), 10, 36)

    # ---- 09_ThuTucKiemThu: dòng 5..31 (ghi đè dòng mẫu)
    ws = wb['09_ThuTucKiemThu']
    for i, (step, group, tcs, before, data, mins, how, cleanup, note) in enumerate(PROCEDURE):
        for c, v in enumerate([step, group, tcs, before, data, mins, how, None, cleanup, note], 1):
            ws.cell(5 + i, c).value = v
    tidy(ws, 5, 4 + len(PROCEDURE), 10, 31)

    # ---- 10_KetQuaKiemThu: mỗi lượt chạy x mỗi TC, dòng 7..86
    ws = wb['10_KetQuaKiemThu']
    row = 5
    used_runs = runs[-1:]  # sổ ghi kết quả: lượt chạy cuối; độ ổn định ghi ở sheet 13
    for ri, run in enumerate(used_runs, 1):
        when = datetime.fromisoformat(run['start']).astimezone(VN).strftime('%d/%m %H:%M')
        for tc in TCS:
            ts = match(run['tests'], tc[0])
            mins = round(sum(t['duration'] for t in ts) / 60000, 2)
            vals = [f'L{len(runs)}', when, tc[0], VERSION, ENV_MOBILE if tc[9] == 'resp' else ENV, observed(tc, ts), verdict(ts),
                    tc[10] or None, 'kichban_tu_dong/bao_cao/report.html; ảnh lỗi: bao_cao/anh/' + (ts[0]['title'] + '.png' if ts else '') if verdict(ts) == 'Không đạt' else 'kichban_tu_dong/bao_cao/report.html',
                    mins, 'Selenium + pytest (tự động)', None]
            for c, v in enumerate(vals, 1):
                ws.cell(row, c).value = v
            row += 1
    assert row <= 87, row
    tidy(ws, 5, row - 1, 12, 86)

    # ---- 11_BaoCaoLoi: dòng 6..
    ws = wb['11_BaoCaoLoi']
    for i, b in enumerate(BUGS):
        r = 5 + i
        code, tcs, title, pre, steps, actual, expected, sev, prio = b
        vals = [code, '08/12', None, tcs, ycs([t.strip() for t in tcs.split(',')]), title, ENV, VERSION, pre, steps, actual, expected, sev, prio, 'Luôn tái hiện',
                'kichban_tu_dong/bao_cao/report.html (ảnh chụp màn hình gắn kèm ca ' + tcs + ')', 'Mới', None, None, None]
        for c, v in enumerate(vals, 1):
            ws.cell(r, c).value = v

    tidy(ws, 5, 4 + len(BUGS), 20, 40)

    # ---- 13_KichBanTuDong phần B: dòng 17..41
    ws = wb['13_KichBanTuDong']
    groups = [
        ('home', 'Kiểm thử trang chủ: hiển thị, điều hướng, flash sale, hiệu năng', 'Không', 'Đối chiếu tiêu đề trang, các khu vực, dữ liệu Top bán chạy với API, % giảm giá flash sale, ảnh lỗi, lỗi JS, thời gian DOMContentLoaded'),
        ('search', 'Tìm kiếm và lọc danh mục với nhiều bộ từ khóa', 'du_lieu/tu_khoa_tim_kiem.csv (4 bộ từ khóa); số sách mỗi danh mục lấy từ /api/books lúc chạy', 'Kiểm URL, số kết quả "Tìm thấy N cuốn sách", tên sách/tác giả, không có alert khi nhập XSS, không có "Lỗi máy chủ"'),
        ('detail', 'Chi tiết sách, số lượng mua và giỏ hàng khi chưa đăng nhập', 'Dữ liệu sách lấy từ API lúc chạy', 'So thông tin với API; giá trị biên số lượng; trạng thái nút khi hết hàng; nội dung alert; URL không vào /checkout'),
        ('auth', 'Đăng nhập / đăng ký: kiểm thử âm, bảo mật', 'Dữ liệu ghi trong kịch bản; tài khoản thật qua biến môi trường TEST_EMAIL, TEST_PASSWORD', 'validationMessage HTML5; thông báo lỗi; đọc nhật ký mạng của Chrome để biết form có gửi request hay không; chặn /api/auth/register bằng Chrome DevTools Protocol'),
        ('api', 'Kiểm thử API sách và đăng nhập', 'Dữ liệu ghi trong kịch bản', 'Status code, cấu trúc JSON, thứ tự sắp xếp, 404, không có 5xx, thời gian phản hồi < 2 s'),
        ('pages', 'Điều hướng các trang tĩnh và trang 404', 'Danh sách 11 đường dẫn trong kịch bản', 'HTTP 200, không hiện trang 404, có nội dung; href link chính sách'),
        ('resp', 'Giao diện điện thoại (giả lập Pixel 7)', '4 đường dẫn trong kịch bản', 'scrollWidth không lớn hơn chiều rộng màn hình; tìm kiếm hoạt động'),
    ]
    for i, (g, name, src, checks) in enumerate(groups):
        r = 15 + i
        tcs = [t for t in TCS if t[9] == g]
        codes = [t[0] for t in tcs]
        n_run = n_pass = 0
        durations = []
        stable = True
        per_test = {}
        for run in runs:
            ts = [t for c in codes for t in match(run['tests'], c) if t['status'] != 'skipped']
            if not ts: continue
            n_run += 1
            ok = all(t['status'] == 'passed' for t in ts)
            n_pass += ok
            durations.append(sum(t['duration'] for t in ts) / 1000)
            for t in ts:
                per_test.setdefault(t['title'], set()).add(t['status'] == 'passed')
        flaky = [k.split(' - ')[0] for k, v in per_test.items() if len(v) > 1]
        if n_run < 3:
            stab = 'Chưa đủ số lần chạy để kết luận'
        elif flaky:
            stab = 'Không ổn định – ' + ', '.join(flaky) + ' lúc đạt lúc không'
        else:
            stab = 'Ổn định'
        fails_always = sorted({k.split(' - ')[0] for k, v in per_test.items() if v == {False}})
        if fails_always:
            bug_codes = sorted({t[10] for t in tcs if t[10]})
            stab += (f'. "Số lần đạt" tính khi MỌI ca trong kịch bản đều đạt; '
                     f'{", ".join(fails_always)} luôn không đạt vì phát hiện lỗi thật ({", ".join(bug_codes)}), không phải do kịch bản hỏng')
        note_tc = f'{tcs[0][0]} đến {tcs[-1][0]} ({len(tcs)} ca)'
        cmd = f'cd kichban_tu_dong; pytest {FILES[g]}'
        env = 'Python 3.10+, Chrome; đã chạy "pip install -r requirements.txt"; có mạng tới sahafa.dungcan.id.vn'
        vals = [f'KBA-{i+1:02d}', name, note_tc, 'Selenium 4.51, pytest 9.1, pytest-html 4.2, requests (Python 3.13)', FILES[g], cmd, env, src, checks,
                n_run, n_pass, stab, round(sum(durations) / len(durations), 1) if durations else None, None]
        for c, v in enumerate(vals, 1):
            ws.cell(r, c).value = v
        if fails_always:
            print(g, 'luôn fail:', fails_always)

    tidy(ws, 15, 14 + len(groups), 14, 35)

    # ---- 14_MaTranTruyVet: mỗi yêu cầu một dòng, từ dòng 5
    ws = wb['14_MaTranTruyVet']
    last_tests = runs[-1]['tests']
    bug_of = {t[0]: t[10] for t in TCS}
    assert len(REQS) <= 56
    for i, req in enumerate(REQS):
        code, group, tcs = req[0], req[1], req[8]
        kbs = sorted({KB_OF[t] for t in tcs})
        pts = sorted({p for t in tcs for p in PT_OF.get(t, [])})
        ts = [x for t in tcs for x in match(last_tests, t)]
        ran = [x for x in ts if x['status'] != 'skipped']
        if not ran:
            state, result = 'Bị chặn', '—'   # chỉ có ca bị bỏ qua (thiếu tài khoản test)
        else:
            state = 'Đã chạy'
            result = 'Đạt' if all(x['status'] == 'passed' for x in ran) else 'Không đạt'
        bugs = sorted({bug_of[t] for t in tcs if bug_of[t]})
        vals = [code, group, ', '.join(kbs), ', '.join(pts) or '—', ', '.join(tcs), state, result, ', '.join(bugs) or None, 'Có']
        for c, v in enumerate(vals, 1):
            ws.cell(5 + i, c).value = v
    for r in range(5, 61):
        ws.cell(r, 10).value = f'=IF(A{r}="","",IF(COUNTBLANK(B{r}:E{r})>0,"Thiếu thiết kế",IF(F{r}<>"Đã chạy","Chưa chạy","Đầy đủ")))'
    tidy(ws, 5, 4 + len(REQS), 10, 60)

    # ---- 15_BaoCaoTongKet (cột B)
    ws = wb['15_BaoCaoTongKet']
    last = runs[-1]
    tot = len(last['tests'])
    passed = sum(t['status'] == 'passed' for t in last['tests'])
    skipped = sum(t['status'] == 'skipped' for t in last['tests'])
    failed = tot - passed - skipped
    first = datetime.fromisoformat(runs[0]['start']).astimezone(VN)
    lastd = datetime.fromisoformat(last['start']).astimezone(VN)
    ws['B4'] = f'Website nhà sách Sahafa – https://sahafa.dungcan.id.vn. {VERSION}.'
    ws['B5'] = f'Từ {first:%d/%m/%Y} đến {lastd:%d/%m/%Y}'
    ws['B7'] = ('Trang chủ; tìm kiếm và lọc danh mục; chi tiết sách và số lượng mua; giỏ hàng, mua ngay, thanh toán khi CHƯA đăng nhập; '
                'đăng nhập/đăng ký (kiểm thử âm, XSS, SQL Injection); API sách và đăng nhập; các trang tĩnh, trang 404; giao diện điện thoại. '
                f'Tổng {len(TCS)} ca kiểm thử ({tot} test tự động khi tách theo bộ dữ liệu), tự động hoá 100% bằng Selenium + pytest.')
    ws['B8'] = ('Các chức năng CẦN ĐĂNG NHẬP: thêm/sửa/xoá giỏ hàng, đặt hàng và thanh toán, lịch sử đơn hàng, thông tin tài khoản, quên mật khẩu, '
                'đăng ký thành công – vì chưa có tài khoản test và không muốn tạo dữ liệu rác/đơn hàng thật trên hệ thống đang chạy. '
                'Trang quản trị (admin), chatbot, thông báo – ngoài phạm vi. Chỉ kiểm trên Chromium, chưa kiểm Firefox/Safari.')
    ws['B12'] = ('1) BUG-01/BUG-02: người chưa đăng nhập vẫn vào được trang thanh toán – lỗ hổng phân quyền ở luồng mua hàng, rủi ro cao nhất. '
                 '2) BUG-03: lọc danh mục hỏng hoàn toàn và API trả 500 – chức năng duyệt sách chính không dùng được. '
                 '3) BUG-04: không tìm được theo tác giả dù giao diện hứa hẹn – người dùng tìm sách thất bại.')
    ws['B13'] = f'Cả 9 lỗi (BUG-01 đến BUG-09) đang ở trạng thái Mới. Lượt chạy cuối: {passed} đạt, {failed} không đạt, {skipped} bỏ qua / {tot}. Rủi ro cao nếu phát hành: BUG-01, BUG-02, BUG-03, BUG-04.'
    ws['B14'] = ('Luồng mua hàng sau đăng nhập (giỏ hàng, số lượng, tổng tiền, thanh toán) – vì đã thấy lỗi số lượng vượt tồn kho và lỗi chặn đăng nhập ở checkout; '
                 'phần tìm kiếm/lọc phía backend (đã có lỗi 500 và lỗi tìm theo tác giả); tính nhất quán dữ liệu "Đã bán" giữa các khu vực.')
    ws['B16'] = ('Selenium + pytest đáng dùng cho kiểm thử hồi quy: cả bộ 82 test chạy bằng một lệnh trong khoảng 1 phút 45 giây (ban đầu 11 phút; tối ưu bằng chế độ tải trang eager và dùng chung một Chrome, dọn sạch trạng thái giữa các test), báo cáo HTML có ảnh chụp ca lỗi. '
                 'Gọi API bằng requests nhanh hơn nhiều (12 ca dưới 5 giây) nên kiểm dữ liệu/backend ở tầng API, chỉ dùng giao diện cho luồng người dùng. '
                 'Không đáng dùng cho kiểm tra giao diện chỉ làm một lần. Khó khăn thực tế: XPath contains(@class,"group") khớp nhầm "group-hover"; '
                 'thẻ <a> có pointer-events-none phải bấm vào div cha; thông báo dạng toast biến mất nhanh nên phải chờ đồng thời cả alert lẫn chữ trên trang; '
                 'đo hiệu năng (TC_HOME_10) dao động giữa các lần chạy.')
    for c in ['B4', 'B5', 'B7', 'B8', 'B12', 'B13', 'B14', 'B16']:
        ws[c].alignment = openpyxl.styles.Alignment(wrap_text=True, vertical='top')

    wb.save(OUT)
    print('saved', OUT, 'last run:', passed, failed, skipped, tot)



def write_run_log(runs):
    """Sinh run_log.md: kết quả từng lần chạy và các bài chưa ổn định."""
    lines = ['# Kết quả chạy toàn bộ bộ kiểm thử nhiều lần liên tiếp', '',
             'Lệnh: `cd kichban_tu_dong; pytest --junitxml=bao_cao/junit_lan<N>.xml`', '',
             '| Lần | Bắt đầu | Thời gian (giây) | Tổng | Đạt | Không đạt | Bỏ qua |', '|---|---|---|---|---|---|---|']
    per_test = {}
    for i, r in enumerate(runs, 1):
        st = [t['status'] for t in r['tests']]
        when = datetime.fromisoformat(r['start']).astimezone(VN).strftime('%d/%m/%Y %H:%M')
        lines.append(f"| {i} | {when} | {r['duration']/1000:.0f} | {len(st)} | {st.count('passed')} | {st.count('failed')} | {st.count('skipped')} |")
        for t in r['tests']:
            per_test.setdefault(t['title'], []).append(t['status'])
    always = sorted(k for k, v in per_test.items() if set(v) == {'failed'})
    flaky = sorted(k for k, v in per_test.items() if 'passed' in v and 'failed' in v)
    lines += ['', f'## Luôn không đạt ở cả {len(runs)} lần ({len(always)} bài) – do lỗi thật của website, xem BUG_REPORT.md', '']
    lines += [f'- `{k}`' for k in always]
    lines += ['', '## Lúc đạt lúc không (chưa ổn định)', '']
    lines += [f'- `{k}`: ' + ', '.join(per_test[k]) for k in flaky] or ['- Không có']
    lines += ['', '## Bỏ qua', '', '- `test_tc_auth_11_dang_nhap_thanh_cong`: chưa đặt biến môi trường TEST_EMAIL / TEST_PASSWORD.']
    with open(os.path.join(HERE, 'run_log.md'), 'w', encoding='utf-8') as f:
        f.write("\n".join(lines) + "\n")
    print('run_log.md:', len(always), 'luôn lỗi,', len(flaky), 'không ổn định')


if __name__ == '__main__':
    main()
    write_run_log(load_runs())
