"""KBA-07 – Giao diện điện thoại (Chrome giả lập Pixel 7)."""
import pytest

from locators import Header
from pages.home_page import HomePage


@pytest.mark.mobile
@pytest.mark.parametrize("path", ["/", "/books/the-hobbit", "/books?search=hobbit", "/cart"])
def test_tc_resp_01_khong_tran_ngang(mobile_driver, base_url, path):
    """Trang không rộng hơn màn hình điện thoại (không có thanh cuộn ngang)."""
    HomePage(mobile_driver, base_url).open(path)
    overflow = mobile_driver.execute_script("return document.documentElement.scrollWidth - window.innerWidth")
    assert overflow <= 1, f"Trang rộng hơn màn hình {overflow}px"


@pytest.mark.mobile
def test_tc_resp_02_tim_kiem_tren_dien_thoai(mobile_driver, base_url):
    """Ô tìm kiếm hiện và dùng được trên điện thoại."""
    page = HomePage(mobile_driver, base_url).open("/")
    assert page.visible(Header.SEARCH_INPUT).is_displayed()
    page.search("hobbit")
    assert page.is_visible(("xpath", "//main//*[normalize-space()='The Hobbit']"), timeout=8)
