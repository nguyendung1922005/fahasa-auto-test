import os
from datetime import datetime
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

from utils.api_client import SahafaApiClient
from utils.config import Config
from utils.data_helpers import extract_token

# Output gọn, có màu + bảng tổng hợp (tắt bằng --classic)
pytest_plugins = ["utils.pretty_reporter"]


def pytest_addoption(parser):
    parser.addoption(
        "--headless",
        action="store_true",
        default=Config.HEADLESS,
        help="Chạy Chrome ở chế độ headless",
    )


def pytest_configure(config):
    Path("reports/screenshots").mkdir(parents=True, exist_ok=True)


@pytest.hookimpl(tryfirst=True)
def pytest_collection_modifyitems(config, items):
    """Chia nhóm cho chế độ chạy song song (pytest-xdist --dist loadgroup).

    Mỗi hàm test được phát cho một luồng (worker) riêng. Riêng các test dùng chung
    trạng thái trên server (giỏ hàng/hồ sơ của cùng tài khoản customer, đơn hàng...)
    được gom vào một nhóm để chạy lần lượt trên cùng 1 worker, tránh giẫm dữ liệu nhau.
    Các test chịu tải cũng chạy lần lượt để số liệu đo không bị nhiễu bởi nhau.
    """
    for item in items:
        if item.get_closest_marker("load"):
            item.add_marker(pytest.mark.xdist_group("load"))
        elif item.get_closest_marker("destructive") or "clean_customer_cart" in item.fixturenames:
            item.add_marker(pytest.mark.xdist_group("shared_state"))


def _build_chrome_options(headless: bool, mobile: bool = False) -> Options:
    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--ignore-certificate-errors")
    # Bật thu thập JS console log cho TC_M1_09 và TC_M6_04
    options.set_capability("goog:loggingPrefs", {"browser": "ALL"})

    if mobile:
        # Kích thước mô phỏng Pixel 7 (khớp Phase 0 trong Luong_Kiem_Thu)
        options.add_experimental_option(
            "mobileEmulation",
            {
                "deviceMetrics": {"width": 412, "height": 915, "pixelRatio": 2.625},
                "userAgent": (
                    "Mozilla/5.0 (Linux; Android 14; Pixel 7) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Mobile Safari/537.36"
                ),
            },
        )
    else:
        options.add_argument("--window-size=1440,900")
    return options


@pytest.fixture
def driver(request):
    headless = request.config.getoption("--headless")
    drv = webdriver.Chrome(options=_build_chrome_options(headless=headless, mobile=False))
    drv.implicitly_wait(0)
    yield drv
    drv.quit()


@pytest.fixture
def mobile_driver(request):
    headless = request.config.getoption("--headless")
    drv = webdriver.Chrome(options=_build_chrome_options(headless=headless, mobile=True))
    drv.implicitly_wait(0)
    yield drv
    drv.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call" or not report.failed:
        return

    drv = item.funcargs.get("driver") or item.funcargs.get("mobile_driver")
    if not drv:
        return

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_name = "".join(c if c.isalnum() or c in "_-" else "_" for c in item.name)
    shot_path = Path("reports/screenshots") / f"{safe_name}_{ts}.png"
    try:
        drv.save_screenshot(str(shot_path))
        b64 = drv.get_screenshot_as_base64()
    except Exception:
        return
    report.user_properties.append(("screenshot", shot_path.as_posix()))

    pytest_html = item.config.pluginmanager.getplugin("html")
    if pytest_html is not None:
        extras = getattr(report, "extras", [])
        extras.append(pytest_html.extras.png(b64, name=f"Screenshot: {shot_path.name}"))
        report.extras = extras


@pytest.fixture(scope="session")
def api() -> SahafaApiClient:
    return SahafaApiClient()


def _login_token(api_client: SahafaApiClient, email: str, password: str, role_label: str) -> str:
    if not email or not password:
        pytest.skip(f"Chưa cấu hình tài khoản {role_label} trong .env")
    resp = api_client.login(email, password)
    token = extract_token(resp.json_data)
    if resp.status_code != 200 or not token:
        pytest.skip(f"Không đăng nhập được {role_label} ({email}): HTTP {resp.status_code}")
    return token


@pytest.fixture(scope="session")
def customer_token(api) -> str:
    return _login_token(api, Config.CUSTOMER_EMAIL, Config.CUSTOMER_PASSWORD, "customer")


@pytest.fixture(scope="session")
def employee_token(api) -> str:
    return _login_token(api, Config.STAFF_EMAIL, Config.STAFF_PASSWORD, "employee")


@pytest.fixture(scope="session")
def admin_token(api) -> str:
    return _login_token(api, Config.ADMIN_EMAIL, Config.ADMIN_PASSWORD, "admin")


@pytest.fixture(scope="session")
def customer2_token(api) -> str:
    return _login_token(api, Config.CUSTOMER2_EMAIL, Config.CUSTOMER2_PASSWORD, "customer2")


@pytest.fixture(scope="session")
def customer_api(customer_token) -> SahafaApiClient:
    return SahafaApiClient(token=customer_token)


@pytest.fixture(scope="session")
def employee_api(employee_token) -> SahafaApiClient:
    return SahafaApiClient(token=employee_token)


@pytest.fixture(scope="session")
def admin_api(admin_token) -> SahafaApiClient:
    return SahafaApiClient(token=admin_token)


def _inject_session(driver, token: str, api_client: SahafaApiClient):
    import json

    driver.get(Config.BASE_URL)
    me = api_client.with_token(token).get("/auth/me")
    user_obj = None
    if me.status_code == 200 and isinstance(me.json_data, dict):
        user_obj = me.json_data.get("user") or me.json_data.get("data") or me.json_data
    driver.execute_script("window.localStorage.setItem('token', arguments[0]);", token)
    if user_obj is not None:
        driver.execute_script(
            "window.localStorage.setItem('user', arguments[0]);", json.dumps(user_obj)
        )
    driver.refresh()
    return driver


@pytest.fixture
def customer_driver(driver, customer_token, api):
    return _inject_session(driver, customer_token, api)


@pytest.fixture
def employee_driver(driver, employee_token, api):
    return _inject_session(driver, employee_token, api)


@pytest.fixture
def admin_driver(driver, admin_token, api):
    return _inject_session(driver, admin_token, api)


@pytest.fixture
def clean_customer_cart(customer_api):
    customer_api.clear_cart()
    yield customer_api
    customer_api.clear_cart()