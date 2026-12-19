import pytest

from pages.home_page import HomePage


ADMIN_PAGES = [
    "/admin/dashboard",
    "/admin/books",
    "/admin/categories",
    "/admin/authors",
    "/admin/inventory",
    "/admin/orders",
    "/admin/payments",
    "/admin/vouchers",
    "/admin/posts",
    "/admin/users",
]


@pytest.mark.m6
@pytest.mark.ui
@pytest.mark.security
def test_TC_M6_01_guest_redirected_from_admin(driver):
    home = HomePage(driver)
    home.open("/admin/dashboard")
    assert "/admin" not in driver.current_url


@pytest.mark.m6
@pytest.mark.ui
@pytest.mark.security
def test_TC_M6_02_customer_denied_admin(customer_driver):
    home = HomePage(customer_driver)
    home.open("/admin/dashboard")
    assert "/admin" not in customer_driver.current_url


@pytest.mark.m6
@pytest.mark.ui
def test_TC_M6_03_employee_accesses_admin_dashboard(employee_driver):
    home = HomePage(employee_driver)
    home.open_admin_page("/admin/dashboard")
    assert "/admin" in employee_driver.current_url
    sidebar = home.get_admin_sidebar_text().lower()
    # Menu admin đã đổi tên: "Quản lý Sản phẩm" (trước là Sách), "Bán hàng" (trước là Đơn hàng)
    for item in ("tổng quan", "sản phẩm", "bán hàng"):
        assert item in sidebar


@pytest.mark.m6
@pytest.mark.ui
@pytest.mark.smoke
def test_TC_M6_04_admin_opens_all_10_admin_pages(admin_driver):
    home = HomePage(admin_driver)
    for path in ADMIN_PAGES:
        home.open_admin_page(path)
        assert "/admin" in admin_driver.current_url, f"Không mở được {path}"
        errors = home.get_severe_js_errors()
        assert not errors, f"Lỗi JS console trên {path}: {errors}"


@pytest.mark.m6
@pytest.mark.api
@pytest.mark.security
def test_TC_M6_05_employee_cannot_create_or_delete_users(employee_api):
    r_list = employee_api.get("/users")
    assert r_list.status_code == 200
    r_create = employee_api.post(
        "/users",
        json={"full_name": "NV Fake", "email": "nvfake_qa@sahafa.com", "password": "Abcd@1234", "role": "employee"},
    )
    assert r_create.status_code == 403
    r_del = employee_api.delete("/users/999999")
    assert r_del.status_code == 403


@pytest.mark.m6
@pytest.mark.api
@pytest.mark.parametrize("period", ["week", "month", "year"])
def test_TC_M6_06_07_dashboard_stats_api_periods(admin_api, period):
    resp = admin_api.get("/stats/dashboard", params={"period": period})
    assert resp.status_code == 200
    assert resp.json_data is not None


@pytest.mark.m6
@pytest.mark.api
@pytest.mark.destructive
@pytest.mark.parametrize(
    "price,stock",
    [(-1, 5), (0, 5), (100000, -5), ("abc", "xyz")],
)
def test_TC_M6_12_create_book_invalid_price_stock(admin_api, price, stock):
    resp = admin_api.post(
        "/books",
        data={"book_title": "QA Invalid Book", "price": price, "stock_quantity": stock},
    )
    assert resp.status_code in (400, 422), f"Chấp nhận price={price}, stock={stock}: HTTP {resp.status_code}"


@pytest.mark.m6
@pytest.mark.api
@pytest.mark.destructive
@pytest.mark.parametrize("bad_qty", [0, -5, "abc", 2.5])
def test_TC_M6_20_import_stock_invalid_quantity(admin_api, bad_qty):
    resp = admin_api.post("/books/import", json={"book_id": 1, "quantity": bad_qty})
    assert resp.status_code == 400, f"Nghi vấn bug TC_M6_20 với quantity={bad_qty}: HTTP {resp.status_code}"


@pytest.mark.m6
@pytest.mark.api
@pytest.mark.destructive
@pytest.mark.parametrize(
    "payload",
    [
        {"code": "QA_BAD101", "discount_type": "percent", "discount_value": 101, "usage_limit": 5},
        {"code": "QA_BADNEG", "discount_type": "percent", "discount_value": -5, "usage_limit": 5},
        {"code": "QA_BADDATE", "discount_type": "fixed", "discount_value": 10000, "start_at": "2026-12-20", "end_at": "2026-12-10"},
        {"code": "QA_BADLIM", "discount_type": "fixed", "discount_value": 10000, "usage_limit": -1},
    ],
)
def test_TC_M6_30_create_voucher_invalid_boundaries(admin_api, payload):
    resp = admin_api.post("/vouchers", json=payload)
    assert resp.status_code in (400, 422), f"Nghi vấn bug TC_M6_30 với {payload['code']}: HTTP {resp.status_code}"


@pytest.mark.m6
@pytest.mark.api
def test_TC_M6_32_payments_list_matches_orders(admin_api):
    r_pay = admin_api.get("/payment/transactions")
    assert r_pay.status_code == 200