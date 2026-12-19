# Sahafa Bookstore — Automated Testing Suite (`sahafa-automation`)

Bộ kiểm thử tự động (UI, API, Bảo mật, Hiệu năng, Chịu tải & E2E) cho website thương mại điện tử **Sahafa Bookstore** (`https://sahafa.dungcan.id.vn`), xây dựng theo mô hình **Page Object Model (POM)** bằng **Selenium WebDriver** và **pytest**, đồng bộ dữ liệu test từ file `Sahafa_AIO_TestCases_test_update.xlsx` (Jira + AIO Tests).

---

## 1. Tổng quan

- **Hệ thống kiểm thử (SUT):** `https://sahafa.dungcan.id.vn` (API tại `/api`, Swagger tại `/api/docs`)
- **Bộ test case nguồn:** `Sahafa_AIO_TestCases_test_update.xlsx` — **273 test case** (66 `Automated`, 207 `Manual`) chia theo 8 module
- **Phạm vi auto:** Bao phủ toàn bộ 66 test case `Automated` cùng các kịch bản API, Security, E2E và chịu tải đồng thời (bao gồm kịch bản **bắn 30 request đăng nhập cùng lúc** ở `TC_M7_54` bằng `ThreadPoolExecutor` + `threading.Barrier`)
- **Nguyên tắc code:** Tách biệt hoàn toàn locator trong `pages/locators.py`, dùng `WebDriverWait` (không dùng `time.sleep`), gắn marker `load` và `destructive` để tránh ảnh hưởng dữ liệu dùng chung trên môi trường thật

---

## 2. Công nghệ & Thư viện (`requirements.txt`)

- **Python:** 3.10+
- `selenium>=4.27.0` — tự động hóa trình duyệt Chrome (desktop & giả lập Pixel 7)
- `pytest>=8.3.0` — thực thi test suite, marker, fixture
- `pytest-html>=4.1.1` — xuất báo cáo HTML tự chứa kèm ảnh chụp màn hình khi UI fail
- `requests>=2.32.0` — kiểm thử API, Security và bắn request đồng thời
- `python-dotenv>=1.0.1` — đọc cấu hình từ file `.env`
- `pytest-xdist>=3.6.0` — chạy nhiều hàm test song song

---

## 3. Cấu trúc thư mục

```text
sahafa-automation/
├── requirements.txt             # Thư viện cần cài
├── pytest.ini                   # Cấu hình pytest, markers, xuất báo cáo mặc định vào reports/
├── .env.example                 # Mẫu biến môi trường (copy thành .env, không commit mật khẩu thật)
├── conftest.py                  # Fixtures Chrome/mobile/headless, token 3 vai trò, chụp ảnh khi fail
│
├── utils/                       # Hàm dùng chung cho UI & API
│   ├── __init__.py
│   ├── config.py                # Đọc URL, tài khoản Phase 0, voucher test, ngưỡng hiệu năng/tải
│   ├── api_client.py            # Wrapper requests.Session, đính Bearer token, send_concurrent()
│   └── data_helpers.py          # Giải mã/giả lập JWT, parse giá VND, p95, SQL error signatures
│
├── pages/                       # Page Object Model (không để locator trong file test)
│   ├── __init__.py
│   ├── locators.py              # Tập trung toàn bộ selector của web Sahafa
│   ├── base_page.py             # Hàm nền: WebDriverWait, hover, DOMContentLoaded, overflow, ảnh lỗi, JS log
│   ├── home_page.py             # Header, tìm kiếm, autocomplete, popup login, chatbot
│   ├── auth_modal.py            # Đăng nhập / Đăng ký / Quên mật khẩu / Hồ sơ
│   ├── catalog_page.py          # Chi tiết sách, tăng/giảm SL, Thêm giỏ / Mua ngay
│   └── cart_page.py             # Giỏ hàng, voucher, checkout
│
├── tests/                       # Kịch bản kiểm thử chia theo đúng 8 module
│   ├── __init__.py
│   ├── test_m1_home.py          # M1-Home (28 TC tổng)
│   ├── test_m2_account.py       # M2-Account (34 TC tổng)
│   ├── test_m3_catalog.py       # M3-Catalog (36 TC tổng)
│   ├── test_m4_cart.py          # M4-Cart (32 TC tổng)
│   ├── test_m5_order.py         # M5-Order (33 TC tổng)
│   ├── test_m6_admin.py         # M6-Admin (37 TC tổng)
│   ├── test_m7_api_sec.py       # M7-API-Sec + chịu tải 30 req đồng thời (62 TC tổng)
│   └── test_e2e_flow.py         # E2E-Flow (11 TC tổng)
│
└── reports/                     # Tự sinh khi chạy: junit.xml, report.html, screenshots/
```

---

## 4. Cài đặt môi trường

```bash
cd sahafa-automation
python -m venv .venv
.venv\Scripts\activate      # Windows PowerShell/CMD (Ubuntu: source .venv/bin/activate)
pip install -r requirements.txt
copy .env.example .env      # Ubuntu: cp .env.example .env
```

Mở file `.env` và kiểm tra/điền trước khi chạy:
- Tài khoản Phase 0: `ADMIN_*`, `STAFF_*`, `CUSTOMER_*`
- Tài khoản test mật khẩu riêng (tránh làm hỏng mật khẩu tài khoản chung): `QA_RESET_EMAIL`, `QA_PWD_EMAIL`, `QA_PWD_PASSWORD`, `QA_FLOW_EMAIL`
- Ngưỡng tải mặc định: `LOAD_LOGIN_CONCURRENCY=30`, `LOAD_BROWSE_CONCURRENCY=30`, `LOAD_WEBHOOK_CONCURRENCY=30`, `LOAD_ORDER_RACE_CONCURRENCY=20`
- Tùy chọn đơn QR có sẵn để chạy test webhook SePay: `TEST_QR_ORDER_ID`, `TEST_QR_ORDER_AMOUNT`

---

## 5. Hướng dẫn chạy kiểm thử

### 5.1. Chạy song song bằng `run_tests.py` (khuyên dùng khi demo)

Mỗi **hàm test** được phát cho một luồng riêng (pytest-xdist, mặc định 6 luồng), nhiều hàm chạy cùng lúc. Kết quả in gọn 1 dòng/hàm, cuối lượt có bảng tổng hợp theo module, tỷ lệ đạt và mức tăng tốc so với chạy tuần tự.

```bash
python run_tests.py                              # toàn bộ test an toàn (~2 phút thay vì ~11 phút)
python run_tests.py TC_M1_01 TC_M3_02 TC_M7_05   # chỉ chạy các hàm được chọn, cùng lúc
python run_tests.py -m m3 -n 8                   # cả module M3 với 8 luồng
python run_tests.py --list -m m2                 # liệt kê các hàm test của M2
python run_tests.py --show TC_M2_01              # hiện cửa sổ Chrome để xem trực tiếp
python run_tests.py -n 0                         # chạy tuần tự 1 luồng để so sánh tốc độ
python run_tests.py --all                        # gồm cả test tải (load) và test ghi dữ liệu
```

Các test dùng chung dữ liệu trên server (giỏ hàng/hồ sơ của cùng tài khoản customer, test `destructive`) được tự động gom vào một nhóm và chạy lần lượt trên cùng một luồng; các test `load` cũng chạy lần lượt để số liệu đo không bị nhiễu. Thêm `--classic` để xem output mặc định của pytest.

### 5.2. Chạy bằng pytest trực tiếp

`pytest.ini` đã cấu hình sẵn `-n 6 --dist loadgroup --tb=short --html=reports/report.html --self-contained-html --junitxml=reports/junit.xml`, nên khi chạy không cần truyền lại `--html=...`. Muốn in số liệu bằng `-s` (vd. TC_M7_54) thì thêm `-n 0` vì chế độ song song không hiện được `print` trực tiếp (số liệu `[TC_...]` của test tải vẫn được in dưới dòng PASS).

```bash
# Chạy an toàn toàn bộ UI + API + Security (không bắn tải, không tạo đơn rác)
pytest -m "not load and not destructive" --headless

# Chạy riêng bộ chịu tải (gồm 30 request đăng nhập đồng thời TC_M7_54)
pytest -m load -s

# Chạy riêng 1 case đăng nhập 30 phát cùng lúc
pytest tests/test_m7_api_sec.py -k "TC_M7_54" -s

# Chạy Smoke test nhanh (loại trừ case có ghi/tạo dữ liệu)
pytest -m "smoke and not destructive"

# Chạy riêng responsive trên giả lập Pixel 7
pytest -m mobile
```

Một số tùy chọn hữu ích khác:
- `pytest -m security` — chỉ chạy nhóm kiểm thử bảo mật (SQLi, XSS, JWT, RBAC, headers, path traversal)
- `pytest -m m1` (tương tự `m2` .. `m7`, `e2e`) — chạy riêng từng module
- `pytest -m "destructive"` — chạy các test tạo/sửa dữ liệu trên server (chỉ chạy sau khi đã cấu hình tài khoản riêng trong `.env`)

### Danh sách markers trong `pytest.ini`
`smoke`, `ui`, `api`, `security`, `performance`, `load`, `mobile`, `e2e`, `destructive`, `m1`, `m2`, `m3`, `m4`, `m5`, `m6`, `m7`.

---

## 6. Báo cáo kết quả

Sau mỗi lượt chạy, kết quả được tự động xuất vào thư mục `reports/`:
- `reports/report.html` — báo cáo chi tiết (nhúng sẵn ảnh chụp màn hình base64 cho test UI bị fail)
- `reports/junit.xml` — file kết quả chuẩn JUnit để import thẳng vào Test Cycle trên AIO Tests / Jira
- `reports/screenshots/` — thư mục lưu ảnh chụp màn hình khi test UI thất bại

---

## 7. Lưu ý trước khi chạy thật

1. Mở DevTools đối chiếu lại các selector trong `pages/locators.py` nếu giao diện bản deploy có thay đổi class/cấu trúc DOM.
2. Không commit file `.env` chứa mật khẩu thật lên Git.
3. Trong `TC_M7_54`, tùy chọn `-s` giúp hiển thị trực tiếp `status_counts`, `avg_ms`, `p95_ms`, `max_ms` trên terminal; lệnh `-k "TC_M7_54"` sẽ chạy cả 2 biến thể (30 login hợp lệ và 30 login trộn 80% đúng / 20% sai).
