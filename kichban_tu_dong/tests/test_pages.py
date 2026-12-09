"""KBA-06 – Điều hướng các trang tĩnh và trang 404."""
import pytest
import requests
from selenium.webdriver.support.ui import WebDriverWait

from locators import AuthModal, Page404
from pages.base_page import BasePage
from pages.home_page import HomePage

STATIC_PAGES = [
    "/about", "/blog", "/flash-sale", "/gift-card", "/trending", "/new-arrivals", "/suggestions",
    "/policy/dieu-khoan-su-dung", "/policy/chinh-sach-bao-mat", "/policy/bao-mat-thanh-toan", "/store-system",
]


@pytest.mark.parametrize("path", STATIC_PAGES)
def test_tc_nav_01_trang_tinh_co_noi_dung(driver, base_url, path):
    """Trang trả HTTP 200, không phải trang 404, có nội dung."""
    assert requests.get(base_url + path, timeout=15).status_code == 200
    page = BasePage(driver, base_url).open(path)
    # Chờ nội dung hiện ra trước; lúc đó trang đã vẽ xong nên kiểm 404 ngay, không phải chờ thêm
    WebDriverWait(driver, 10).until(lambda d: len(page.find(("css selector", "main")).text.strip()) > 20)
    assert not page.is_visible(Page404.TITLE, timeout=0)


def test_tc_nav_02_trang_404(driver, base_url):
    """Đường dẫn không tồn tại hiện trang 404 có nút về trang chủ."""
    page = BasePage(driver, base_url).open("/trang-khong-ton-tai-xyz")
    assert page.is_visible(Page404.CODE) and page.is_visible(Page404.TITLE)
    page.click(Page404.BACK_HOME)
    page.wait_url_matches(r"https?://[^/]+/?$")


def test_tc_nav_03_link_chinh_sach_trong_popup(driver, base_url):
    """Link "Điều khoản sử dụng" và "Chính sách bảo mật" trong popup đăng nhập trỏ tới trang thật."""
    HomePage(driver, base_url).open("/").open_login_modal()
    for loc in (AuthModal.TERMS_LINK, AuthModal.PRIVACY_LINK):
        hrefs = [a.get_attribute("href") for a in driver.find_elements(*loc) if a.is_displayed()]
        assert hrefs and all(not h.endswith("#") for h in hrefs), f"href = {hrefs}"
