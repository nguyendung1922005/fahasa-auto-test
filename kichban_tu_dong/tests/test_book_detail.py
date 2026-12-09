"""KBA-03 – Trang chi tiết sách, số lượng mua, giỏ hàng và thanh toán khi CHƯA đăng nhập."""
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from locators import BookDetail, Cart
from pages.base_page import BasePage
from pages.book_detail_page import BookDetailPage

LOGIN_REQUIRED = "Vui lòng đăng nhập để mua sắm!"


def test_tc_detail_01_thong_tin_khop_api(driver, base_url, api):
    """Tên, giá, tác giả, NXB, mô tả, số đã bán trên trang khớp với API."""
    book = api.get("/books/the-hobbit").json()["data"]
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    assert page.title == book["book_title"]
    assert page.price == book["price"]
    main = page.find(("css selector", "main")).text
    for value in (book["Author"]["author_name"], book["Publisher"]["publisher_name"], book["description"]):
        assert value in main
    assert page.text_of(BookDetail.SOLD) == f"Đã bán {book['total_sold']}"


def test_tc_detail_02_sach_con_hang(driver, base_url):
    """Sách còn hàng: hiện "Còn hàng", hai nút mua bấm được."""
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    assert page.text_of(BookDetail.STOCK_STATUS) == "Còn hàng"
    assert page.find(BookDetail.ADD_TO_CART).is_enabled()
    assert page.find(BookDetail.BUY_NOW).is_enabled()


def test_tc_detail_03_sach_het_hang(driver, base_url):
    """Sách hết hàng: hiện "Hết hàng", hai nút mua bị khóa."""
    page = BookDetailPage(driver, base_url).open_book("sach-het")
    assert page.text_of(BookDetail.STOCK_STATUS) == "Hết hàng"
    assert not page.find(BookDetail.ADD_TO_CART).is_enabled()
    assert not page.find(BookDetail.BUY_NOW).is_enabled()


def test_tc_detail_04_tang_giam_so_luong(driver, base_url):
    """Số lượng mặc định 1; bấm + hai lần thành 3; bấm - một lần thành 2."""
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    assert page.quantity == 1
    page.press_plus(2)
    assert page.quantity == 3
    page.press_minus(1)
    assert page.quantity == 2


def test_tc_detail_05_bien_duoi_so_luong(driver, base_url):
    """Biên dưới: bấm - khi đang là 1 thì vẫn là 1."""
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    page.press_minus(2)
    assert page.quantity == 1


def test_tc_detail_06_bien_tren_so_luong(driver, base_url, api):
    """Biên trên: bấm + quá tồn kho thì số lượng phải dừng ở tồn kho."""
    book = min((b for b in api.all_books() if b["stock_quantity"] > 0), key=lambda b: b["stock_quantity"])
    page = BookDetailPage(driver, base_url).open_book(book["book_slug"])
    page.press_plus(book["stock_quantity"] + 3)
    assert page.quantity <= book["stock_quantity"], \
        f"Tồn kho {book['stock_quantity']} nhưng chọn được {page.quantity}"


def test_tc_detail_07_o_so_luong_chi_doc(driver, base_url):
    """Ô số lượng không cho gõ tay (readonly)."""
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    assert page.find(BookDetail.QTY).get_attribute("readonly") is not None


def test_tc_detail_08_slug_khong_ton_tai(driver, base_url):
    """Đường dẫn sách không tồn tại: hiện thông báo và nút quay lại trang chủ."""
    page = BookDetailPage(driver, base_url).open("/books/khong-ton-tai-abc123")
    assert page.is_visible(BookDetail.NOT_FOUND, timeout=10)
    page.click(BookDetail.BACK_HOME)
    page.wait_url_matches(r"https?://[^/]+/?$")


def test_tc_detail_09_breadcrumb_ve_trang_chu(driver, base_url):
    """Bấm "Trang chủ" trên breadcrumb thì về trang chủ."""
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    page.click(BookDetail.BREADCRUMB_HOME)
    page.wait_url_matches(r"https?://[^/]+/?$")


def test_tc_detail_10_moi_sach_co_gia_hop_le(api):
    """Mọi sách có giá > 0."""
    invalid = [(b["book_slug"], b["price"]) for b in api.all_books() if not b["price"] > 0]
    assert invalid == [], f"Sách có giá không hợp lệ: {invalid}"


def test_tc_cart_01_them_vao_gio_yeu_cau_dang_nhap(driver, base_url):
    """Chưa đăng nhập, bấm "Thêm vào giỏ" thì báo phải đăng nhập và ở lại trang sách."""
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    page.click(BookDetail.ADD_TO_CART)
    assert page.accept_alert() == LOGIN_REQUIRED
    assert page.path == "/books/the-hobbit"


def test_tc_cart_02_mua_ngay_khong_vao_thanh_toan(driver, base_url):
    """Chưa đăng nhập, bấm "Mua Ngay" thì báo phải đăng nhập và KHÔNG chuyển sang /checkout."""
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    page.click(BookDetail.BUY_NOW)
    assert page.accept_alert() == LOGIN_REQUIRED
    try:
        WebDriverWait(driver, 3).until(lambda d: "/checkout" in d.current_url)
        moved = True
    except TimeoutException:
        moved = False
    assert not moved, "Đã bị chuyển sang trang thanh toán dù chưa đăng nhập"


def test_tc_cart_03_gio_hang_trong(driver, base_url):
    """Chưa đăng nhập, giỏ hàng trống; nút "MUA SẮM NGAY" đưa ra khỏi giỏ hàng."""
    page = BasePage(driver, base_url).open("/cart")
    assert "0 sản phẩm" in page.text_of(Cart.HEADING)
    assert page.is_visible(Cart.EMPTY)
    page.click(Cart.SHOP_NOW)
    WebDriverWait(driver, 10).until(lambda d: not d.current_url.rstrip("/").endswith("/cart"))


def test_tc_cart_04_checkout_khi_chua_dang_nhap(driver, base_url):
    """Mở thẳng /checkout khi chưa đăng nhập thì không được thấy form giao hàng."""
    page = BasePage(driver, base_url).open("/checkout")
    assert not page.is_visible(Cart.CHECKOUT_FORM, timeout=5), "Form ĐỊA CHỈ GIAO HÀNG vẫn hiện khi chưa đăng nhập"
