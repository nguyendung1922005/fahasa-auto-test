"""KBA-01 – Trang chủ: hiển thị, điều hướng, Flash Sale, hiệu năng."""
from selenium.webdriver.support.ui import WebDriverWait

from locators import Header
from pages.book_detail_page import BookDetailPage
from pages.home_page import HomePage


def test_tc_home_01_tai_trang_dung_tieu_de(driver, base_url):
    """Trang chủ tải thành công, tiêu đề tab là "SAHAFA - BOOK STORE"."""
    home = HomePage(driver, base_url).open("/")
    assert driver.title == "SAHAFA - BOOK STORE"
    assert home.path == "/"


def test_tc_home_02_header_day_du(driver, base_url):
    """Header có logo, ô tìm kiếm (nhập được) và icon giỏ hàng."""
    home = HomePage(driver, base_url).open("/")
    assert home.visible(Header.LOGO).is_displayed()
    assert home.visible(Header.SEARCH_INPUT).is_enabled()
    assert home.visible(Header.CART_LINK).is_displayed()


def test_tc_home_03_du_cac_khu_vuc(driver, base_url):
    """Có đủ các khu vực nội dung chính của trang chủ."""
    home = HomePage(driver, base_url).open("/")
    home.visible(("xpath", "//*[normalize-space()='Kết thúc trong']"))
    missing = [s for s in HomePage.SECTIONS if not home.has_section(s)]
    assert missing == [], f"Thiếu khu vực: {missing}"


def test_tc_home_04_top_ban_chay_khop_api(driver, base_url, api):
    """4 sách ở "Top Bán Chạy Nhất" trùng 4 sách bán chạy nhất theo API."""
    top = api.get("/books?sort=total_sold&order=DESC&limit=4").json()["data"]
    home = HomePage(driver, base_url).open("/")
    WebDriverWait(driver, 10).until(lambda d: top[0]["book_title"] in home.top_seller_text())
    section = home.top_seller_text()
    for book in top:
        assert book["book_title"] in section


def test_tc_home_05_bam_sach_mo_trang_chi_tiet(driver, base_url, api):
    """Bấm sách bán chạy nhất ở Top Bán Chạy thì mở đúng trang chi tiết sách đó."""
    title = api.get("/books?sort=total_sold&order=DESC&limit=1").json()["data"][0]["book_title"]
    home = HomePage(driver, base_url).open("/")
    home.open_book_card(title)
    home.wait_url_matches(r"/books/[^/?]+$")
    # Trang chi tiết có 2 thẻ h1 (tên sách và khu "Gợi ý cho bạn"); chờ h1 tên sách hiện ra
    WebDriverWait(driver, 10).until(
        lambda d: title in [h.text.strip() for h in d.find_elements("css selector", "main h1")])


def test_tc_home_06_bam_logo_ve_trang_chu(driver, base_url):
    """Đang ở trang sách, bấm logo thì quay về trang chủ."""
    page = BookDetailPage(driver, base_url).open_book("the-hobbit")
    page.click(Header.LOGO)
    page.wait_url_matches(r"https?://[^/]+/?$")


def test_tc_home_07_dong_ho_flash_sale_chay(driver, base_url):
    """Đồng hồ đếm ngược Flash Sale thay đổi theo thời gian."""
    home = HomePage(driver, base_url).open("/")
    first = home.flash_sale_clock()
    WebDriverWait(driver, 5).until(lambda d: home.flash_sale_clock() != first)


def test_tc_home_08_khong_co_anh_loi(driver, base_url):
    """Không có ảnh nào bị lỗi (naturalWidth = 0) trên trang chủ."""
    home = HomePage(driver, base_url).open("/")
    broken = home.broken_images()
    assert broken == [], f"Ảnh lỗi: {broken}"


def test_tc_home_09_khong_co_loi_javascript(driver, base_url):
    """Không có lỗi JavaScript / console error khi tải trang chủ."""
    home = HomePage(driver, base_url).open("/")
    home.visible(("xpath", "//*[normalize-space()='Kết thúc trong']"))
    assert home.console_errors() == []


def test_tc_home_10_hieu_nang_duoi_5_giay(driver, base_url):
    """Trang chủ đạt DOMContentLoaded dưới 5000 ms."""
    home = HomePage(driver, base_url).open("/")
    ms = home.dom_content_loaded_ms()
    print(f"DOMContentLoaded = {ms:.0f} ms")
    assert ms < 5000


def test_tc_home_11_nhan_giam_gia_flash_sale_dung(api):
    """Nhãn % giảm của Flash Sale lệch không quá 1% so với giá thực tế."""
    items = api.get("/books/flash-sale").json()["data"]
    wrong = [
        (b["title"], b["discount"], round((1 - b["price"] / b["oldPrice"]) * 100))
        for b in items if b["oldPrice"] > 0
        if abs(b["discount"] - round((1 - b["price"] / b["oldPrice"]) * 100)) > 1
    ]
    assert wrong == [], f"(tên sách, % ghi trên nhãn, % thực tế): {wrong}"
