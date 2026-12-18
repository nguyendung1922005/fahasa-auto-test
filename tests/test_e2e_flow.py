import time
import pytest

from pages.home_page import HomePage
from utils.config import Config
from utils.data_helpers import extract_items, extract_token


ADDR = {
    "shipping_name": "QA E2E",
    "shipping_phone": "0912345678",
    "shipping_address": "12 Nguyễn Trãi, Thanh Xuân, Hà Nội",
    "payment_method": "COD",
}


@pytest.mark.e2e
@pytest.mark.smoke
@pytest.mark.destructive
def test_TC_E2E_01_new_customer_buy_cod_and_check_stock(api):
    email = f"e2e_{int(time.time())}@mail.com"
    r_reg = api.post("/auth/register", json={"full_name": "QA E2E", "email": email, "password": "Abcd@1234"})
    assert r_reg.status_code in (200, 201)

    r_login = api.login(email, "Abcd@1234")
    assert r_login.status_code == 200
    token = extract_token(r_login.json_data)
    user_api = api.with_token(token)

    book_before = api.get_book(Config.BOOK_SLUG_IN_STOCK).json_data
    b_obj = book_before.get("data", book_before)
    book_id = b_obj.get("book_id")
    stock_before = int(b_obj.get("stock_quantity", 0))
    assert stock_before >= 2, "Tồn kho sách test < 2"

    assert user_api.add_to_cart(book_id, 2).status_code in (200, 201)
    r_order = user_api.post("/orders", json=ADDR)
    assert r_order.status_code in (200, 201)

    orders = extract_items(user_api.get_my_orders().json_data)
    assert len(orders) >= 1
    assert orders[0].get("order_status") == "pending"

    book_after = api.get_book(Config.BOOK_SLUG_IN_STOCK).json_data.get("data", {})
    assert int(book_after.get("stock_quantity", -1)) == stock_before - 2


@pytest.mark.e2e
@pytest.mark.destructive
def test_TC_E2E_02_qr_order_webhook_confirmed_and_admin_sees_paid(clean_customer_cart, admin_api, api):
    book = clean_customer_cart.get_book(Config.BOOK_SLUG_IN_STOCK).json_data
    b_obj = book.get("data", book)
    clean_customer_cart.add_to_cart(b_obj.get("book_id"), 1)

    r_order = clean_customer_cart.post("/orders", json=dict(ADDR, payment_method="bank_transfer"))
    assert r_order.status_code in (200, 201)
    order = (r_order.json_data or {}).get("data") or r_order.json_data
    order_id = order.get("order_id") or order.get("id")
    final_amount = int(float(order.get("final_amount", 0)))

    r_wh = api.post("/payment/sepay-webhook", json={"content": f"SAHAFA {order_id}", "transferAmount": final_amount})
    assert r_wh.status_code == 200

    my_orders = extract_items(clean_customer_cart.get_my_orders().json_data)
    matched = [o for o in my_orders if (o.get("order_id") or o.get("id")) == order_id]
    assert matched and matched[0].get("payment_status") == "paid"
    assert admin_api.get("/orders/admin").status_code == 200


@pytest.mark.e2e
@pytest.mark.destructive
def test_TC_E2E_06_admin_cancel_order_restores_stock(clean_customer_cart, admin_api, api):
    b_before = api.get_book(Config.BOOK_SLUG_IN_STOCK).json_data
    b_obj = b_before.get("data", b_before)
    book_id = b_obj.get("book_id")
    stock_before = int(b_obj.get("stock_quantity", 0))

    clean_customer_cart.add_to_cart(book_id, 2)
    r_order = clean_customer_cart.post("/orders", json=ADDR)
    assert r_order.status_code in (200, 201)
    order = (r_order.json_data or {}).get("data") or r_order.json_data
    order_id = order.get("order_id") or order.get("id")

    r_cancel = admin_api.put(f"/orders/admin/{order_id}", json={"order_status": "cancelled"})
    assert r_cancel.status_code == 200

    b_after = api.get_book(Config.BOOK_SLUG_IN_STOCK).json_data.get("data", {})
    assert int(b_after.get("stock_quantity", -1)) == stock_before, (
        "Nghi vấn bug TC_E2E_06: hủy đơn không hoàn lại tồn kho!"
    )


@pytest.mark.e2e
@pytest.mark.security
def test_TC_E2E_09_cross_role_rbac_flow(customer_driver, customer_api, employee_api, admin_api):
    home = HomePage(customer_driver)
    home.open("/admin/dashboard")
    assert "/admin" not in customer_driver.current_url

    assert customer_api.get("/orders/admin").status_code == 403
    assert employee_api.get("/orders/admin").status_code == 200
    assert employee_api.delete("/users/999999").status_code == 403
    assert admin_api.get("/users").status_code == 200