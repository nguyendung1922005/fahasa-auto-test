import pytest

from pages.cart_page import CartPage
from pages.locators import CheckoutLocators
from utils.config import Config
from utils.data_helpers import extract_items


SAMPLE_ADDRESS = {
    "shipping_name": "Nguyễn Văn QA",
    "shipping_phone": "0912345678",
    "shipping_address": "12 Nguyễn Trãi, Nhân Chính, Thanh Xuân, Hà Nội",
    "payment_method": "COD",
}


@pytest.mark.m5
@pytest.mark.ui
@pytest.mark.smoke
def test_TC_M5_01_checkout_displays_sections_and_required_marks(customer_driver, clean_customer_cart):
    book = clean_customer_cart.get_book(Config.BOOK_SLUG_IN_STOCK).json_data
    clean_customer_cart.add_to_cart(book.get("data", book).get("book_id"), 1)
    cart = CartPage(customer_driver)
    cart.open_checkout()
    body = cart.get_body_text().lower()
    for kw in ("địa chỉ giao hàng", "phương thức vận chuyển", "phương thức thanh toán"):
        assert kw in body, f"Thiếu khu vực '{kw}' trên trang /checkout"
    # Khu vực mã giảm giá không còn tiêu đề chữ, chỉ còn ô "Nhập mã giảm giá" + nút "Áp dụng"
    assert cart.is_visible(CheckoutLocators.VOUCHER_INPUT), "Thiếu ô nhập mã giảm giá trên trang /checkout"
    assert cart.count_required_markers() >= 4


@pytest.mark.m5
@pytest.mark.ui
def test_TC_M5_03_checkout_empty_fields_blocked(customer_driver, clean_customer_cart):
    book = clean_customer_cart.get_book(Config.BOOK_SLUG_IN_STOCK).json_data
    clean_customer_cart.add_to_cart(book.get("data", book).get("book_id"), 1)
    cart = CartPage(customer_driver)
    cart.open_checkout()
    if not cart.use_new_empty_address():
        pytest.fail("Không xoá trắng được form địa chỉ — dừng để tránh tạo đơn thật")
    cart.click_place_order()
    msg = cart.get_toast_or_alert_text().lower()
    # Web báo một trong hai thông điệp tuỳ ô nào được kiểm tra trước
    assert "địa chỉ" in msg or "thông tin người nhận" in msg, f"Không thấy thông báo chặn đặt hàng: {msg!r}"


@pytest.mark.m5
@pytest.mark.api
@pytest.mark.destructive
@pytest.mark.parametrize(
    "voucher_code",
    [Config.VOUCHER_EXPIRED, Config.VOUCHER_FULL],
    ids=["EXPIRED", "FULL"],
)
def test_TC_M5_19_invalid_voucher_not_applied_via_api(clean_customer_cart, voucher_code):
    book = clean_customer_cart.get_book(Config.BOOK_SLUG_IN_STOCK).json_data
    obj = book.get("data", book)
    unit_price = float(obj.get("price", 0))
    clean_customer_cart.add_to_cart(obj.get("book_id"), 1)

    payload = dict(SAMPLE_ADDRESS, voucher_code=voucher_code)
    resp = clean_customer_cart.post("/orders", json=payload)
    if resp.status_code in (200, 201):
        order = (resp.json_data or {}).get("data") or resp.json_data
        expected_ship = 0 if unit_price > 500000 else 30000
        assert float(order.get("final_amount", 0)) >= unit_price + expected_ship, (
            f"Nghi vấn bug TC_M5_19: voucher '{voucher_code}' vẫn được giảm giá!"
        )
    else:
        assert resp.status_code in (400, 422)


@pytest.mark.m5
@pytest.mark.api
def test_TC_M5_23_order_with_empty_cart_returns_400(clean_customer_cart):
    resp = clean_customer_cart.post("/orders", json=SAMPLE_ADDRESS)
    assert resp.status_code == 400


@pytest.mark.m5
@pytest.mark.api
@pytest.mark.destructive
def test_TC_M5_27_sepay_webhook_exact_amount(api):
    if not Config.TEST_QR_ORDER_ID or Config.TEST_QR_ORDER_AMOUNT <= 0:
        pytest.skip("Cần cấu hình TEST_QR_ORDER_ID và TEST_QR_ORDER_AMOUNT trong .env")
    resp = api.post(
        "/payment/sepay-webhook",
        json={
            "content": f"SAHAFA {Config.TEST_QR_ORDER_ID}",
            "transferAmount": Config.TEST_QR_ORDER_AMOUNT,
        },
    )
    assert resp.status_code == 200


@pytest.mark.m5
@pytest.mark.api
def test_TC_M5_29_sepay_webhook_underpaid_not_confirmed(api):
    if not Config.TEST_QR_ORDER_ID or Config.TEST_QR_ORDER_AMOUNT <= 0:
        pytest.skip("Cần cấu hình TEST_QR_ORDER_ID và TEST_QR_ORDER_AMOUNT trong .env")
    resp = api.post(
        "/payment/sepay-webhook",
        json={
            "content": f"SAHAFA {Config.TEST_QR_ORDER_ID}",
            "transferAmount": Config.TEST_QR_ORDER_AMOUNT - 1,
        },
    )
    assert resp.status_code == 200
    assert "không đủ" in resp.text.lower() or "amount" in resp.text.lower()


@pytest.mark.m5
@pytest.mark.api
def test_TC_M5_30_sepay_webhook_invalid_or_empty_content(api):
    r1 = api.post("/payment/sepay-webhook", json={"content": "chuyen tien an trua", "transferAmount": 50000})
    r2 = api.post("/payment/sepay-webhook", json={})
    assert r1.status_code == 200 and r2.status_code == 200


@pytest.mark.m5
@pytest.mark.api
def test_TC_M5_31_sepay_webhook_nonexistent_order(api):
    resp = api.post("/payment/sepay-webhook", json={"content": "SAHAFA 99999999", "transferAmount": 100000})
    assert resp.status_code == 200
    assert "không tìm thấy" in resp.text.lower() or "not found" in resp.text.lower()