import pytest

from pages.catalog_page import CatalogPage
from pages.home_page import HomePage
from utils.config import Config
from utils.data_helpers import assert_no_sql_leak, extract_items, extract_total


@pytest.mark.m3
@pytest.mark.ui
@pytest.mark.smoke
def test_TC_M3_01_search_by_title_enter(driver):
    home = HomePage(driver)
    home.open_home()
    home.search_enter("hobbit")
    home.wait_url_contains("search=hobbit")
    assert "the hobbit" in home.get_body_text().lower()


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_02_search_by_button(driver):
    home = HomePage(driver)
    home.open_home()
    home.search_by_button("Sapiens")
    home.wait_url_contains("Sapiens")
    assert "sapiens" in home.get_body_text().lower()


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_03_search_by_author(driver):
    home = HomePage(driver)
    home.open_home()
    home.search_enter("Tolkien")
    home.wait_url_contains("Tolkien")
    count = CatalogPage(driver).parse_result_count()
    assert count >= 1, "Nghi vấn bug TC_M3_03: Tìm theo tác giả trả 0 kết quả"


@pytest.mark.m3
@pytest.mark.ui
@pytest.mark.parametrize("keyword", ["HoBBiT", "   hobbit   "], ids=["TC_M3_04_case", "TC_M3_05_trim"])
def test_TC_M3_04_05_search_case_and_trim(driver, keyword):
    home = HomePage(driver)
    home.open_home()
    home.search_enter(keyword)
    assert "the hobbit" in home.get_body_text().lower()


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_06_search_vietnamese_diacritics(driver):
    home = HomePage(driver)
    home.open_home()
    home.search_enter("Bạch Dạ Hành")
    assert "bạch dạ hành" in home.get_body_text().lower()


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_07_search_no_results_and_go_home(driver):
    home = HomePage(driver)
    home.open_home()
    home.search_enter("zzqqxxkhongtontai")
    cat = CatalogPage(driver)
    assert cat.parse_result_count() == 0
    cat.click_go_home()
    assert driver.current_url.rstrip("/") == Config.BASE_URL


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_08_empty_search_stays_on_page(driver):
    home = HomePage(driver)
    home.open_home()
    home.search_enter("")
    assert "search=" not in driver.current_url


@pytest.mark.m3
@pytest.mark.ui
@pytest.mark.security
def test_TC_M3_09_search_xss_escaped(driver):
    home = HomePage(driver)
    home.open_home()
    home.search_enter("<img src=x onerror=alert(1)>")
    assert not home.has_alert(timeout=1.5), "LỖ HỔNG XSS: popup alert xuất hiện!"
    assert CatalogPage(driver).parse_result_count() == 0


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_10_search_autocomplete_suggestions(driver):
    home = HomePage(driver)
    home.open_home()
    home.type_search_for_autocomplete("hob")
    items = home.get_autocomplete_items()
    assert any("hobbit" in el.text.lower() for el in items), "Không thấy gợi ý The Hobbit"


@pytest.mark.m3
@pytest.mark.ui
@pytest.mark.security
def test_TC_M3_11_search_special_sql_chars(driver, api):
    total_books = extract_total(api.get_books(limit=1000).json_data)
    home = HomePage(driver)
    home.open_home()
    home.search_enter("' OR 1=1 -- %_&")
    body = home.get_body_text()
    assert_no_sql_leak(body)
    found = CatalogPage(driver).parse_result_count()
    assert found < total_books or found == 0


@pytest.mark.m3
@pytest.mark.ui
@pytest.mark.parametrize("slug", ["horror", "fantasy", "mystery"])
def test_TC_M3_12_filter_category_count_matches_api(driver, api, slug):
    api_resp = api.get_books(category=slug, limit=1000)
    assert api_resp.status_code == 200
    expected_n = len(extract_items(api_resp.json_data))
    cat = CatalogPage(driver)
    cat.open(f"/books?category={slug}")
    assert cat.parse_result_count() == expected_n


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_13_click_fantasy_category_from_home(driver):
    home = HomePage(driver)
    home.open_home()
    home.click_category_fantasy()
    home.wait_url_contains("category=fantasy")
    assert CatalogPage(driver).parse_result_count() >= 1


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_14_book_detail_matches_api(driver, api):
    resp = api.get_book(Config.BOOK_SLUG_IN_STOCK)
    assert resp.status_code == 200
    book = resp.json_data.get("data", resp.json_data)
    expected_title = book.get("book_title") or book.get("title")

    cat = CatalogPage(driver)
    cat.open(f"/books/{Config.BOOK_SLUG_IN_STOCK}")
    assert expected_title.lower() in cat.get_book_title().lower()


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_15_in_stock_book_buttons_enabled(driver):
    cat = CatalogPage(driver)
    cat.open(f"/books/{Config.BOOK_SLUG_IN_STOCK}")
    assert cat.is_in_stock()
    add_en, buy_en = cat.are_buy_buttons_enabled()
    assert add_en and buy_en


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_16_out_of_stock_book_buttons_disabled(driver):
    cat = CatalogPage(driver)
    cat.open(f"/books/{Config.BOOK_SLUG_OUT_OF_STOCK}")
    assert cat.is_out_of_stock()
    add_en, buy_en = cat.are_buy_buttons_enabled()
    assert not add_en and not buy_en


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_17_18_quantity_plus_minus_and_lower_bound(driver):
    cat = CatalogPage(driver)
    cat.open(f"/books/{Config.BOOK_SLUG_IN_STOCK}")
    # TC_M3_18: biên dưới = 1
    cat.decrease_qty(2)
    assert cat.get_quantity() == 1
    # TC_M3_17: 1 -> 3 -> 2
    cat.increase_qty(2)
    assert cat.get_quantity() == 3
    cat.decrease_qty(1)
    assert cat.get_quantity() == 2


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_19_quantity_upper_bound_stock(driver, api):
    books = extract_items(api.get_books(limit=100).json_data)
    # Bỏ các sách QA tải lên không có slug (không mở được trang chi tiết)
    in_stock = [b for b in books if int(b.get("stock_quantity", 0)) > 0 and b.get("book_slug")]
    assert in_stock, "Không có sách còn hàng"
    smallest = min(in_stock, key=lambda b: int(b["stock_quantity"]))
    stock = int(smallest["stock_quantity"])
    slug = smallest["book_slug"]

    cat = CatalogPage(driver)
    cat.open(f"/books/{slug}")
    cat.increase_qty(min(stock + 3, 25))
    assert cat.get_quantity() <= stock


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_20_quantity_input_readonly(driver):
    cat = CatalogPage(driver)
    cat.open(f"/books/{Config.BOOK_SLUG_IN_STOCK}")
    assert cat.is_quantity_readonly()


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_21_invalid_book_slug_not_found(driver):
    cat = CatalogPage(driver)
    cat.open("/books/khong-ton-tai-abc123")
    assert "không tìm thấy sách" in cat.get_body_text().lower()
    cat.click_go_home()
    assert driver.current_url.rstrip("/") == Config.BASE_URL


@pytest.mark.m3
@pytest.mark.ui
def test_TC_M3_22_breadcrumb_returns_home(driver):
    cat = CatalogPage(driver)
    cat.open(f"/books/{Config.BOOK_SLUG_IN_STOCK}")
    assert "trang chủ" in cat.get_breadcrumb_text().lower()
    cat.click_breadcrumb_home()
    assert driver.current_url.rstrip("/") == Config.BASE_URL


@pytest.mark.m3
@pytest.mark.api
def test_TC_M3_23_all_books_positive_price(api):
    resp = api.get_books(limit=1000)
    assert resp.status_code == 200
    for b in extract_items(resp.json_data):
        assert float(b.get("price", 0)) > 0, f"Giá không hợp lệ: {b}"


@pytest.mark.m3
@pytest.mark.api
def test_TC_M3_26_27_pagination_api(api):
    p1 = api.get_books(limit=5, page=1)
    p2 = api.get_books(limit=5, page=2)
    assert p1.status_code == 200 and p2.status_code == 200
    ids1 = {b.get("book_id") for b in extract_items(p1.json_data)}
    ids2 = {b.get("book_id") for b in extract_items(p2.json_data)}
    assert ids1.isdisjoint(ids2), "Trang 1 và trang 2 bị trùng sách"

    p_high = api.get_books(limit=5, page=9999)
    assert p_high.status_code == 200 and len(extract_items(p_high.json_data)) == 0
    p_bad = api.get_books(page=0, limit=-1)
    assert p_bad.status_code < 500


@pytest.mark.m3
@pytest.mark.api
@pytest.mark.security
def test_TC_M3_32_guest_cannot_post_review(api):
    resp = api.post("/reviews", json={"book_id": 1, "rating": 5, "comment": "Guest test"})
    assert resp.status_code == 401


@pytest.mark.m3
@pytest.mark.api
@pytest.mark.destructive
@pytest.mark.parametrize("bad_rating", [0, 6, None, "abc"])
def test_TC_M3_34_review_invalid_rating_boundaries(customer_api, bad_rating):
    resp = customer_api.post("/reviews", json={"book_id": 1, "rating": bad_rating, "comment": "QA BVA"})
    assert resp.status_code == 400, f"Nghi vấn bug TC_M3_34 với rating={bad_rating}: HTTP {resp.status_code}"