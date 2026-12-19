import re
import pytest
from selenium.webdriver.common.by import By

from pages.auth_modal import AuthModal
from pages.home_page import HomePage
from utils.config import Config
from utils.data_helpers import extract_items, parse_vnd_price


@pytest.mark.m1
@pytest.mark.ui
@pytest.mark.smoke
def test_TC_M1_01_homepage_loads_with_title(driver):
    home = HomePage(driver)
    home.open_home()
    assert "404" not in home.get_body_text()
    assert home.get_title().strip() == "SAHAFA - BOOK STORE"


@pytest.mark.m1
@pytest.mark.ui
@pytest.mark.smoke
def test_TC_M1_02_header_elements_and_account_hover(driver):
    home = HomePage(driver)
    home.open_home()
    assert home.is_header_complete()
    home.hover_account_icon()
    body = home.get_body_text()
    assert "Đăng nhập" in body and "Đăng ký" in body


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_03_homepage_main_sections(driver):
    home = HomePage(driver)
    home.open_home()
    home.scroll_to_bottom()
    body = home.get_body_text().lower()
    expected = [
        "top bán chạy nhất",
        "flash sale",
        "danh mục sách",
        "xu hướng mua sắm",
        "sách mới tuyển chọn",
        "gợi ý cho bạn",
    ]
    missing = [s for s in expected if s not in body]
    assert not missing, f"Thiếu khu vực trên trang chủ: {missing}"


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_04_top_sellers_match_api(driver, api):
    resp = api.get_books(sort="total_sold", order="DESC", limit=4)
    assert resp.status_code == 200
    books = extract_items(resp.json_data)
    assert len(books) == 4
    api_titles = [b.get("book_title", "").strip() for b in books]

    home = HomePage(driver)
    home.open_home()
    body = home.get_body_text()
    positions = [body.find(t) for t in api_titles]
    assert all(p >= 0 for p in positions), f"Thiếu sách Top bán chạy trên UI: {api_titles}"
    assert positions == sorted(positions), f"Thứ tự trên UI chưa khớp lượt bán API: {api_titles}"


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_05_click_book_opens_detail(driver):
    home = HomePage(driver)
    home.open_home()
    home.click_first_book_on_home()
    home.wait_url_contains("/books/")
    h1 = home.get_text((By.TAG_NAME, "h1"))
    assert len(h1) > 0


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_06_click_logo_returns_home(driver):
    home = HomePage(driver)
    home.open(f"/books/{Config.BOOK_SLUG_IN_STOCK}")
    home.click_logo()
    assert driver.current_url.rstrip("/") == Config.BASE_URL


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_07_flash_sale_countdown_ticks(driver):
    home = HomePage(driver)
    home.open_home()
    first = home.get_countdown_text()
    assert first, "Không thấy đồng hồ đếm ngược Flash Sale"
    second = home.wait_countdown_changes(first, timeout=4.0)
    assert second != first


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_08_no_broken_images_on_home(driver):
    home = HomePage(driver)
    home.open_home()
    home.scroll_to_bottom()
    broken = home.get_broken_images()
    assert not broken, f"Ảnh bị lỗi trên trang chủ: {broken}"


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_09_no_severe_js_errors_on_home(driver):
    home = HomePage(driver)
    home.open_home()
    errors = home.get_severe_js_errors()
    assert not errors, f"Lỗi JS console trên trang chủ: {errors}"


@pytest.mark.m1
@pytest.mark.ui
@pytest.mark.performance
def test_TC_M1_10_homepage_dom_content_loaded_under_5s(driver):
    home = HomePage(driver)
    home.open_home()
    dcl_ms = home.get_dom_content_loaded_ms()
    print(f"[TC_M1_10] DOMContentLoaded = {dcl_ms:.1f} ms")
    assert 0 < dcl_ms < Config.MAX_DOM_CONTENT_LOADED_MS


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_11_flash_sale_discount_label_accuracy(driver, api):
    resp = api.get_flash_sale()
    assert resp.status_code == 200
    books = extract_items(resp.json_data)
    assert books, "API flash-sale trả về danh sách rỗng"

    expected_pct = {}
    for b in books:
        old_p = float(b.get("oldPrice") or b.get("original_price") or b.get("price") or 0)
        sale_p = float(b.get("price") or b.get("salePrice") or old_p)
        if old_p > 0:
            title = (b.get("book_title") or b.get("title") or "").strip()
            expected_pct[title] = (1.0 - sale_p / old_p) * 100.0

    home = HomePage(driver)
    home.open_home()
    cards = home.get_flash_sale_cards()
    for card in cards:
        txt = card.text
        for title, actual_pct in expected_pct.items():
            if title and title in txt:
                m = re.search(r"-?\s*(\d+(?:\.\d+)?)\s*%", txt)
                if m:
                    ui_pct = float(m.group(1))
                    assert abs(ui_pct - actual_pct) <= 1.0, (
                        f"Sách '{title}': nhãn {ui_pct}% lệch > 1% so với thực tế {actual_pct:.2f}%"
                    )


@pytest.mark.m1
@pytest.mark.ui
@pytest.mark.parametrize(
    "path",
    [
        "/about",
        "/blog",
        "/flash-sale",
        "/gift-card",
        "/trending",
        "/new-arrivals",
        "/suggestions",
        "/store-system",
    ],
)
def test_TC_M1_12_static_and_event_pages_load(driver, path):
    home = HomePage(driver)
    home.open(path)
    body = home.get_body_text()
    assert "trang không tìm thấy" not in body.lower()
    assert len(body.strip()) > 20


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_13_not_found_page_and_home_button(driver):
    home = HomePage(driver)
    home.open("/trang-khong-ton-tai-xyz")
    assert "trang không tìm thấy" in home.get_body_text().lower()
    home.click_go_home()
    assert driver.current_url.rstrip("/") == Config.BASE_URL


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_14_policy_links_in_login_modal(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_login_modal()
    modal = AuthModal(driver)
    links = modal.get_policy_links()
    for label, href in links.items():
        assert "/policy/" in href and not href.endswith("#"), f"Link {label} sai href: {href}"
        driver.get(href)
        assert len(home.get_body_text().strip()) > 20


@pytest.mark.m1
@pytest.mark.mobile
@pytest.mark.ui
@pytest.mark.parametrize("path", ["/", "/books/the-hobbit", "/books?search=hobbit", "/cart"])
def test_TC_M1_15_mobile_no_horizontal_overflow(mobile_driver, path):
    page = HomePage(mobile_driver)
    page.open(path)
    assert not page.has_horizontal_overflow(), f"Tràn ngang trên Pixel 7 ở đường dẫn {path}"


@pytest.mark.m1
@pytest.mark.mobile
@pytest.mark.ui
def test_TC_M1_16_mobile_search_usable(mobile_driver):
    home = HomePage(mobile_driver)
    home.open_home()
    home.search_enter("hobbit")
    home.wait_url_contains("search=hobbit")
    assert "the hobbit" in home.get_body_text().lower()


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_22_blog_displays_only_published_posts(driver, api):
    resp = api.get_posts()
    assert resp.status_code == 200
    posts = extract_items(resp.json_data)
    draft_titles = {
        (p.get("title") or "").strip()
        for p in posts
        if str(p.get("status", "")).lower() in ("draft", "nhap")
    }
    home = HomePage(driver)
    home.open("/blog")
    cards = home.get_blog_cards()
    assert len(cards) > 0, "Trang /blog không hiển thị bài viết nào"
    body = home.get_body_text()
    for dt in draft_titles:
        assert dt not in body, f"Bài nháp bị lộ trên /blog: {dt}"


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_23_blog_invalid_slug_shows_not_found(driver):
    home = HomePage(driver)
    home.open("/blog/khong-ton-tai-abc")
    body = home.wait_body_contains_any(("không tìm thấy", "404"))
    assert "không tìm thấy" in body or "404" in body


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_27_chatbot_rejects_empty_and_whitespace(driver):
    home = HomePage(driver)
    home.open_home()
    home.open_chatbot()
    before = home.get_chat_messages_text()
    home.send_chat_message("")
    home.send_chat_message("     ")
    assert home.get_chat_messages_text() == before


@pytest.mark.m1
@pytest.mark.ui
def test_TC_M1_28_chatbot_handles_blocked_api_gracefully(driver):
    home = HomePage(driver)
    home.open_home()
    home.block_urls(["*api/chat*"])
    try:
        home.open_chatbot()
        home.send_chat_message("Xin chào")
        msg = home.get_chat_messages_text().lower()
        assert any(k in msg for k in ("lỗi", "không thể kết nối", "thử lại", "gián đoạn")), (
            f"Không thấy thông báo lỗi thân thiện trên khung chat: {msg}"
        )
        assert home.is_chat_input_usable(), "Khung chat bị treo sau khi API lỗi"
    finally:
        home.clear_blocked_urls()