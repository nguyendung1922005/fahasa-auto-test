import json
import pytest

from pages.auth_modal import AuthModal
from pages.home_page import HomePage
from utils.config import Config
from utils.data_helpers import decode_jwt_payload, find_sensitive_keys


@pytest.mark.m2
@pytest.mark.ui
@pytest.mark.smoke
def test_TC_M2_01_open_login_modal(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    assert AuthModal(driver).is_login_form_visible()


@pytest.mark.m2
@pytest.mark.ui
def test_TC_M2_02_switch_to_register_tab(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    modal.switch_to_register_tab()
    assert modal.is_register_form_visible()


@pytest.mark.m2
@pytest.mark.ui
def test_TC_M2_03_toggle_show_password(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    modal.fill_login("user@sahafa.com", "abc12345")
    assert modal.get_password_input_type() == "password"
    modal.toggle_show_password()
    assert modal.get_password_input_type() == "text"


@pytest.mark.m2
@pytest.mark.ui
def test_TC_M2_04_empty_login_blocked(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    modal.submit_login()
    assert not modal.get_local_storage("token")


@pytest.mark.m2
@pytest.mark.ui
def test_TC_M2_05_invalid_email_format_login_blocked(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    modal.login("abc@", "123456")
    assert not modal.get_local_storage("token")


@pytest.mark.m2
@pytest.mark.ui
def test_TC_M2_06_wrong_credentials_generic_error(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    modal.login(Config.CUSTOMER_EMAIL, "Sai@12345")
    msg1 = modal.get_error_or_message()
    assert not modal.get_local_storage("token")

    modal.login("khongco@sahafa.com", "123456")
    msg2 = modal.get_error_or_message()
    assert not modal.get_local_storage("token")
    assert "không đúng" in msg1.lower() or "không đúng" in msg2.lower()


@pytest.mark.m2
@pytest.mark.ui
@pytest.mark.security
def test_TC_M2_07_sqli_login_form_blocked(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    modal.login("' OR 1=1 --", "' OR '1'='1")
    assert not modal.get_local_storage("token")
    assert "500" not in modal.get_body_text()


@pytest.mark.m2
@pytest.mark.ui
@pytest.mark.parametrize(
    "name,email,password",
    [
        ("Test QA", "abc.com", "Abcd@1234"),  # TC_M2_08: email sai định dạng
        ("Test QA", "qa_bva7@mail.com", "Ab1@xyz"),  # TC_M2_09: mật khẩu 7 ký tự
        ("", "qa_empty@mail.com", "Abcd@1234"),  # TC_M2_10: bỏ trống họ tên
    ],
    ids=["TC_M2_08_invalid_email", "TC_M2_09_short_password", "TC_M2_10_empty_name"],
)
def test_TC_M2_08_to_10_register_validation(driver, name, email, password):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    modal.switch_to_register_tab()
    modal.fill_register(name, email, password)
    modal.submit_register()
    assert not modal.get_local_storage("token")


@pytest.mark.m2
@pytest.mark.ui
@pytest.mark.smoke
def test_TC_M2_11_login_success_and_jwt_role(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    modal.login(Config.CUSTOMER_EMAIL, Config.CUSTOMER_PASSWORD)
    assert modal.is_modal_closed(), "Popup đăng nhập không đóng sau khi đăng nhập thành công"

    token = modal.get_local_storage("token")
    assert token, "Không có key 'token' trong localStorage"
    payload = decode_jwt_payload(token)
    user_raw = modal.get_local_storage("user")
    user_obj = json.loads(user_raw) if user_raw else {}
    role = user_obj.get("role") or payload.get("role")
    assert role == "customer", f"Kỳ vọng role=customer, thực tế: {role}"


@pytest.mark.m2
@pytest.mark.api
def test_TC_M2_13_register_duplicate_email_rejected(api):
    resp = api.post(
        "/auth/register",
        json={"full_name": "QA Tester", "email": Config.CUSTOMER_EMAIL, "password": "Abcd@1234"},
    )
    assert resp.status_code in (400, 409)


@pytest.mark.m2
@pytest.mark.api
@pytest.mark.parametrize("weak_pwd", ["abcd@1234", "Abcd@abcd", "Abcd12345"])
def test_TC_M2_14_register_weak_password_rejected(api, weak_pwd):
    resp = api.post(
        "/auth/register",
        json={"full_name": "QA Weak", "email": f"qa_weak_{abs(hash(weak_pwd))}@mail.com", "password": weak_pwd},
    )
    assert resp.status_code == 400


@pytest.mark.m2
@pytest.mark.api
@pytest.mark.security
@pytest.mark.destructive
def test_TC_M2_19_forgot_password_must_not_leak_new_password(api):
    # Dùng tài khoản test riêng qa_reset@sahafa.com để tránh đổi mật khẩu user@sahafa.com dùng chung
    resp = api.post("/auth/forgot-password", json={"email": Config.QA_RESET_EMAIL})
    assert resp.status_code < 500
    leaks = find_sensitive_keys(resp.json_data)
    assert not leaks, f"LỖ HỔNG: forgot-password trả về mật khẩu mới trong JSON: {leaks}"


@pytest.mark.m2
@pytest.mark.ui
@pytest.mark.smoke
def test_TC_M2_20_logout_clears_session(customer_driver):
    home = HomePage(customer_driver)
    home.click_logout()
    assert not home.get_local_storage("token")
    home.open("/user/profile")
    assert not home.get_local_storage("token")


@pytest.mark.m2
@pytest.mark.ui
def test_TC_M2_21_session_persists_after_refresh(customer_driver):
    customer_driver.refresh()
    home = HomePage(customer_driver)
    assert home.get_local_storage("token")
    home.open("/user/profile")
    assert "@" in home.get_body_text() or Config.CUSTOMER_EMAIL in home.get_body_text()


@pytest.mark.m2
@pytest.mark.ui
@pytest.mark.security
def test_TC_M2_22_invalid_token_rejected_on_cart(driver, api):
    resp = api.with_token("abc.def.ghi").get("/cart")
    assert resp.status_code in (401, 403)
    home = HomePage(driver)
    home.open_home()
    home.set_local_storage("token", "abc.def.ghi")
    home.open("/cart")
    assert "giỏ hàng của bạn đang trống" in home.get_body_text().lower() or "đăng nhập" in home.get_body_text().lower()


@pytest.mark.m2
@pytest.mark.api
def test_TC_M2_23_profile_matches_me_api_without_password(customer_api):
    resp = customer_api.get("/auth/me")
    assert resp.status_code == 200
    assert not find_sensitive_keys(resp.json_data, keys={"password", "password_hash"})


@pytest.mark.m2
@pytest.mark.api
@pytest.mark.destructive
def test_TC_M2_25_update_profile_invalid_phone_or_empty_name(customer_api):
    r1 = customer_api.put("/auth/me", json={"full_name": ""})
    r2 = customer_api.put("/auth/me", json={"phone": "abc123"})
    assert r1.status_code == 400 or r2.status_code == 400, (
        f"Nghi vấn bug TC_M2_25: r1={r1.status_code}, r2={r2.status_code}"
    )


@pytest.mark.m2
@pytest.mark.api
@pytest.mark.security
@pytest.mark.destructive
def test_TC_M2_32_change_password_rejects_weak_password(api):
    login = api.login(Config.QA_PWD_EMAIL, Config.QA_PWD_PASSWORD)
    if login.status_code != 200:
        pytest.skip("Chưa tạo tài khoản qa_pwd@sahafa.com ở Phase 0")
    token = login.json_data.get("token")
    resp = api.with_token(token).post(
        "/auth/change-password",
        json={"oldPassword": Config.QA_PWD_PASSWORD, "newPassword": "abcdefgh"},
    )
    assert resp.status_code == 400, f"Nghi vấn bug TC_M2_32: chấp nhận mật khẩu yếu ({resp.status_code})"


@pytest.mark.m2
@pytest.mark.security
def test_TC_M2_34_guest_cannot_access_profile(driver, api):
    resp = api.get("/auth/me")
    assert resp.status_code == 401
    home = HomePage(driver)
    home.open("/user/profile")
    assert Config.CUSTOMER_EMAIL not in home.get_body_text()