"""KBA-04 – Đăng nhập / Đăng ký: kiểm thử âm và bảo mật.

Tài khoản thật KHÔNG ghi trong code. Muốn chạy ca đăng nhập thành công, đặt biến môi trường:
    $env:TEST_EMAIL="..."; $env:TEST_PASSWORD="..."
"""
import os
import time

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support.ui import WebDriverWait

from locators import AuthModal as L
from pages.auth_modal import AuthModal
from pages.home_page import HomePage


@pytest.fixture
def modal(driver, base_url):
    """Mở trang chủ và mở popup Đăng nhập trước mỗi bài."""
    HomePage(driver, base_url).open("/").open_login_modal()
    return AuthModal(driver, base_url)


def no_request_sent(modal, url_part, wait_seconds=3):
    """True nếu trong wait_seconds giây trang KHÔNG gửi request nào tới url_part.
    Dùng chờ tường minh: chờ điều kiện "đã có request"; hết giờ mà chưa có thì nghĩa là không gửi."""
    seen = []

    def request_appeared(_):
        seen.extend(modal.requests_sent(url_part))
        return bool(seen)

    try:
        WebDriverWait(modal.driver, wait_seconds, poll_frequency=0.3).until(request_appeared)
        return False
    except TimeoutException:
        return True


def test_tc_auth_01_mo_popup_dang_nhap(modal):
    """Popup đăng nhập có ô Email, Mật khẩu và link Quên mật khẩu."""
    for loc in (L.EMAIL, L.PASSWORD, L.FORGOT_PASSWORD):
        assert modal.visible(loc).is_displayed()


def test_tc_auth_02_chuyen_tab_dang_ky(modal):
    """Tab Đăng ký có Họ tên, Email, Mật khẩu, nút Đăng ký."""
    modal.switch_to_register()
    for loc in (L.FULL_NAME, L.EMAIL, L.REG_PASSWORD, L.REGISTER_SUBMIT):
        assert modal.visible(loc).is_displayed()


def test_tc_auth_03_nut_hien_mat_khau(modal):
    """Bấm "Hiện" thì ô mật khẩu đổi từ password sang text."""
    box = modal.type(L.PASSWORD, "abc12345")
    assert box.get_attribute("type") == "password"
    modal.click(L.SHOW_PASSWORD)
    assert box.get_attribute("type") == "text"


def test_tc_auth_04_bo_trong_email_mat_khau(modal):
    """Bỏ trống cả hai ô: trình duyệt báo bắt buộc, không gửi request đăng nhập."""
    modal.click(L.LOGIN_SUBMIT)
    assert modal.validation_message(L.EMAIL) != ""
    assert no_request_sent(modal, "/api/auth/login")


def test_tc_auth_05_email_sai_dinh_dang(modal):
    """Email không có @ thì bị chặn."""
    modal.login("email-sai-dinh-dang", "Matkhau123")
    assert modal.validation_message(L.EMAIL) != ""


def test_tc_auth_06_dang_nhap_sai_thong_tin(modal):
    """Sai email/mật khẩu: hiện "Email hoặc mật khẩu không đúng", vẫn ở popup."""
    msg = "Email hoặc mật khẩu không đúng"
    modal.login("khongtontai_autotest@example.com", "SaiMatKhau123")

    def message_shown(d):
        # Thông báo có thể là hộp thoại alert hoặc dòng chữ trên trang: chờ cái nào xuất hiện trước
        try:
            alert = d.switch_to.alert
            text = alert.text
            alert.accept()
            return msg in text
        except Exception:
            return msg in d.page_source

    WebDriverWait(modal.driver, 10, poll_frequency=0.2).until(message_shown)
    assert modal.visible(L.LOGIN_SUBMIT).is_displayed()


def test_tc_auth_07_chong_sql_injection(modal):
    """Mật khẩu kiểu SQL Injection không đăng nhập được (vẫn ở popup, không lỗi máy chủ)."""
    modal.login("admin@sahafa.com", "' OR '1'='1' -- ")
    modal.accept_alert(timeout=5)
    assert modal.visible(L.LOGIN_SUBMIT).is_displayed()
    assert "Lỗi máy chủ" not in modal.page_text()


def test_tc_auth_08_dang_ky_email_sai_dinh_dang(modal):
    """Đăng ký với email "abc" thì bị chặn."""
    modal.block_urls("*/api/auth/register*")
    modal.switch_to_register()
    modal.register("Nguyễn Văn Test", "abc", "Matkhau123")
    assert modal.validation_message(L.EMAIL) != ""


def test_tc_auth_09_dang_ky_mat_khau_duoi_8_ky_tu(modal):
    """Mật khẩu 3 ký tự: form không được gửi request đăng ký (placeholder yêu cầu tối thiểu 8)."""
    modal.block_urls("*/api/auth/register*")  # chặn để không tạo tài khoản rác nếu form vẫn gửi
    modal.switch_to_register()
    modal.register("Nguyễn Văn Test", f"autotest_{int(time.time())}@example.com", "123")
    assert no_request_sent(modal, "/api/auth/register"), "Form vẫn gửi request đăng ký với mật khẩu 3 ký tự"


def test_tc_auth_10_dang_ky_bo_trong_ho_ten(modal):
    """Bỏ trống họ tên: form không gửi request đăng ký."""
    modal.block_urls("*/api/auth/register*")
    modal.switch_to_register()
    modal.register("", f"autotest_{int(time.time())}@example.com", "Matkhau123")
    assert no_request_sent(modal, "/api/auth/register")


@pytest.mark.can_dang_nhap
def test_tc_auth_11_dang_nhap_thanh_cong(modal):
    """Tài khoản đúng: popup đóng."""
    email, password = os.environ.get("TEST_EMAIL"), os.environ.get("TEST_PASSWORD")
    if not email or not password:
        pytest.skip("Chưa đặt biến môi trường TEST_EMAIL / TEST_PASSWORD")
    modal.login(email, password)
    WebDriverWait(modal.driver, 10).until(lambda d: not modal.is_visible(L.LOGIN_SUBMIT, timeout=1))
