"""Cấu hình dùng chung cho toàn bộ bài kiểm thử (pytest tự đọc file này).

- Trước khi chạy: kiểm tra website và API còn hoạt động; không đạt thì tạm dừng cả lượt
  (kế hoạch kiểm thử, mục 10 và 11).
- Gắn cho mỗi test: mã TC, kịch bản (KB), yêu cầu (YC), độ ưu tiên lấy từ hồ sơ (fill_excel.py).
  Chọn chạy theo kịch bản / ưu tiên: pytest -m KB04, pytest -m uu_tien_cao, pytest -m smoke.
- Có thể chạy song song (pytest -n 4 -m "not tuan_tu" rồi pytest -m tuan_tu) nhưng máy chủ Sahafa
  không chịu được nhiều Chrome cùng lúc (sinh timeout giả), nên kết quả chính thức chạy tuần tự.
- Fixture `driver`: dùng chung MỘT Chrome cho cả lượt chạy (mở/đóng Chrome tốn ~4,6 giây mỗi lần);
  trước mỗi test dọn sạch alert, tab thừa, cookie, localStorage, sessionStorage, request bị chặn,
  nhật ký. Thêm --chrome-rieng để quay về cách cũ: mỗi test một Chrome mới.
- Fixture `mobile_driver`: Chrome giả lập điện thoại Pixel 7 (cũng dùng chung).
- Khi một bài kiểm thử lỗi: tự chụp màn hình và gắn vào báo cáo HTML.
"""
import base64
import os

import pytest
import requests
from selenium import webdriver

# Hồ sơ kiểm thử (mã TC, kịch bản, yêu cầu, ưu tiên) khai báo một chỗ trong fill_excel.py
from fill_excel import KB_OF, TCS, YC_OF, match

BASE_URL = os.environ.get("BASE_URL", "https://sahafa.dungcan.id.vn")

# Ca dùng cho bước kiểm tra nhanh (sheet 09, bước 2)
SMOKE = {"TC_HOME_01", "TC_API_01"}
# Ca đo thời gian: phải chạy một mình, không chạy song song (nhiều Chrome cùng lúc làm chậm số đo)
TIMING = {"TC_HOME_10", "TC_API_12"}
PRIORITY_MARK = {"Cao": "uu_tien_cao", "Trung bình": "uu_tien_trung_binh", "Thấp": "uu_tien_thap"}


def pytest_addoption(parser):
    parser.addoption("--headed", action="store_true", help="Mở cửa sổ trình duyệt để xem (mặc định chạy ẩn)")
    parser.addoption("--chrome-rieng", action="store_true",
                     help="Mỗi test mở một Chrome mới (chậm hơn ~3 lần; mặc định dùng chung một Chrome và dọn sạch giữa các test)")
    parser.addoption("--bo-qua-kiem-tra-nhanh", action="store_true",
                     help="Không kiểm tra website/API còn hoạt động trước khi chạy")


def pytest_configure(config):
    config.addinivalue_line("markers", "smoke: kiểm tra nhanh website và API còn hoạt động (sheet 09, bước 2)")
    config.addinivalue_line("markers", "tuan_tu: ca đo thời gian, không chạy song song với ca khác")
    for mark in PRIORITY_MARK.values():
        config.addinivalue_line("markers", f"{mark}: độ ưu tiên của ca kiểm thử (sheet 07)")
    for kb in sorted(set(KB_OF.values())):
        config.addinivalue_line("markers", f"{kb.replace('-', '')}: kịch bản {kb} (sheet 05)")


# ---------- Tiêu chuẩn bắt đầu / tạm dừng (kế hoạch kiểm thử, mục 10 và 11) ----------
def pytest_sessionstart(session):
    """Website hoặc API không phản hồi bình thường thì dừng cả lượt, không chạy lẻ ca."""
    if hasattr(session.config, "workerinput"):  # tiến trình con của pytest-xdist: tiến trình chính đã kiểm rồi
        return
    if session.config.getoption("--bo-qua-kiem-tra-nhanh") or session.config.getoption("--collect-only"):
        return
    for url in (BASE_URL + "/", BASE_URL + "/api/books?limit=1"):
        try:
            status = requests.get(url, timeout=20).status_code
        except requests.RequestException as exc:
            status = type(exc).__name__
        if status != 200:
            pytest.exit(f"TẠM DỪNG LƯỢT CHẠY: {url} trả về {status}. "
                        "Chạy lại khi website và API hoạt động bình thường.", returncode=3)


# ---------- Gắn mã TC, kịch bản, yêu cầu, ưu tiên cho từng test ----------
def _case_of(name):
    return next((tc for tc in TCS if match([{"title": name}], tc[0])), None)


def pytest_collection_modifyitems(config, items):
    for item in items:
        tc = _case_of(item.name)
        if tc is None:
            continue
        code, prio = tc[0], tc[8]
        kb = KB_OF[code]
        item.add_marker(kb.replace("-", ""))          # ví dụ: pytest -m KB04
        item.add_marker(PRIORITY_MARK[prio])          # ví dụ: pytest -m uu_tien_cao
        if code in SMOKE:
            item.add_marker("smoke")                  # pytest -m smoke
        if code in TIMING:
            item.add_marker("tuan_tu")                # chạy riêng, không song song
        # user_properties được ghi vào JUnit XML và hiện ở cột báo cáo HTML
        item.user_properties += [("ma_tc", code), ("kich_ban", kb),
                                 ("yeu_cau", ", ".join(YC_OF.get(code, []))), ("uu_tien", prio)]


def _chrome_options(config, mobile=False):
    options = webdriver.ChromeOptions()
    # Chỉ chờ HTML sẵn sàng (DOMContentLoaded), không chờ mọi ảnh tải xong: nhanh hơn và tránh
    # timeout 30 giây khi máy chủ chậm. Các test đều chờ tường minh đúng phần tử cần dùng.
    options.page_load_strategy = "eager"
    if not config.getoption("--headed"):
        options.add_argument("--headless=new")
    options.add_argument("--lang=vi-VN")
    # Bật nhật ký console (để kiểm lỗi JavaScript) và nhật ký mạng (để biết trang có gửi request hay không)
    options.set_capability("goog:loggingPrefs", {"browser": "ALL", "performance": "ALL"})
    if mobile:
        options.add_experimental_option("mobileEmulation", {
            "deviceMetrics": {"width": 412, "height": 915, "pixelRatio": 2.625},
            "userAgent": "Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 "
                         "(KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36",
        })
    else:
        options.add_argument("--window-size=1366,768")
    return options


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


def _new_chrome(config, mobile=False):
    drv = webdriver.Chrome(options=_chrome_options(config, mobile))
    drv.set_page_load_timeout(30)
    return drv


def _reset(drv, mobile, clear_cache):
    """Đưa Chrome dùng chung về trạng thái sạch như vừa mở: không alert, một tab, không cookie,
    không localStorage/sessionStorage, không chặn request, nhật ký trống. Trả False nếu Chrome đã hỏng."""
    try:
        try:
            drv.switch_to.alert.dismiss()
        except Exception:
            pass
        for handle in drv.window_handles[1:]:
            drv.switch_to.window(handle)
            drv.close()
        drv.switch_to.window(drv.window_handles[0])
        if drv.current_url.startswith(BASE_URL):
            drv.execute_script("try { localStorage.clear(); sessionStorage.clear(); } catch (e) {}")
        drv.get("about:blank")
        drv.execute_cdp_cmd("Network.enable", {})
        drv.execute_cdp_cmd("Network.setBlockedURLs", {"urls": []})
        drv.execute_cdp_cmd("Network.clearBrowserCookies", {})
        drv.execute_cdp_cmd("Storage.clearDataForOrigin", {"origin": BASE_URL, "storageTypes": "all"})
        if clear_cache:  # ca đo thời gian: đo với bộ nhớ đệm trống như người dùng mới
            drv.execute_cdp_cmd("Network.clearBrowserCache", {})
        if not mobile:
            drv.set_window_size(1366, 768)
        drv.get_log("browser")       # bỏ nhật ký của test trước
        drv.get_log("performance")
        return True
    except Exception:
        return False


def _driver_for(request, mobile):
    """Mặc định dùng chung một Chrome cho cả lượt (nhanh); --chrome-rieng: mỗi test một Chrome mới."""
    config = request.config
    if config.getoption("--chrome-rieng"):
        drv = _new_chrome(config, mobile)
        request.addfinalizer(drv.quit)
        return drv
    cache = config._chrome_dung_chung = getattr(config, "_chrome_dung_chung", {})
    drv = cache.get(mobile)
    clear_cache = request.node.get_closest_marker("tuan_tu") is not None
    if drv is None or not _reset(drv, mobile, clear_cache):
        if drv is not None:
            try:
                drv.quit()
            except Exception:
                pass
        drv = cache[mobile] = _new_chrome(config, mobile)
    return drv


def pytest_unconfigure(config):
    for drv in getattr(config, "_chrome_dung_chung", {}).values():
        try:
            drv.quit()
        except Exception:
            pass


@pytest.fixture
def driver(request):
    drv = _driver_for(request, mobile=False)
    request.node._driver = drv  # để hook bên dưới lấy được driver khi chụp màn hình
    return drv


@pytest.fixture
def mobile_driver(request):
    drv = _driver_for(request, mobile=True)
    request.node._driver = drv
    return drv


# ---------- Gắn ảnh chụp màn hình vào báo cáo khi bài kiểm thử lỗi ----------
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    drv = getattr(item, "_driver", None)
    if report.when == "call" and report.failed and drv is not None:
        os.makedirs("bao_cao/anh", exist_ok=True)
        path = os.path.join("bao_cao", "anh", f"{item.name}.png".replace("/", "_"))
        try:
            drv.save_screenshot(path)
            png = base64.b64encode(open(path, "rb").read()).decode()
            html_plugin = item.config.pluginmanager.getplugin("html")
            if html_plugin is not None:
                extras = getattr(report, "extras", [])
                extras.append(html_plugin.extras.png(png, "Ảnh màn hình khi lỗi"))
                report.extras = extras
        except Exception:
            pass


def pytest_html_report_title(report):
    report.title = "Báo cáo kiểm thử tự động – Sahafa Book Store"


_COLUMNS = [("ma_tc", "Mã TC"), ("kich_ban", "Kịch bản"), ("yeu_cau", "Yêu cầu"), ("uu_tien", "Ưu tiên")]


def pytest_html_results_table_header(cells):
    for i, (_, title) in enumerate(_COLUMNS):
        cells.insert(2 + i, f"<th>{title}</th>")


def pytest_html_results_table_row(report, cells):
    props = dict(getattr(report, "user_properties", []))
    for i, (key, _) in enumerate(_COLUMNS):
        cells.insert(2 + i, f"<td>{props.get(key, '')}</td>")
