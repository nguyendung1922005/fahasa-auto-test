"""KBA-02 – Tìm kiếm và lọc sách theo danh mục."""
import pytest

from helpers import read_csv
from locators import Header, Home, SearchResult
from pages.home_page import HomePage

# Các bộ dữ liệu đọc từ tệp du_lieu/tu_khoa_tim_kiem.csv
SEARCH_CASES = read_csv("tu_khoa_tim_kiem.csv")


def found_title(page, title):
    return page.is_visible(("xpath", f"//main//*[normalize-space()='{title}']"), timeout=8)


@pytest.mark.parametrize("row", SEARCH_CASES, ids=[r["ma_tc"] for r in SEARCH_CASES])
def test_tc_search_tim_theo_ten_sach(driver, base_url, row):
    """TC_SEARCH_01/04/05/06 – nhập từ khóa, nhấn Enter, kết quả có đúng sách mong đợi."""
    page = HomePage(driver, base_url).open("/")
    page.search(row["tu_khoa"])
    page.wait_url_matches(r"/books\?search=")
    assert found_title(page, row["sach_mong_doi"]), f"Không thấy '{row['sach_mong_doi']}' khi tìm '{row['tu_khoa']}'"


def test_tc_search_02_tim_bang_nut_kinh_lup(driver, base_url):
    """Bấm nút kính lúp cũng tìm được."""
    page = HomePage(driver, base_url).open("/")
    page.search("Sapiens", press_enter=False)
    page.wait_url_matches(r"search=Sapiens")
    assert page.is_visible(("xpath", "//main//*[contains(normalize-space(),'Sapiens')]"), timeout=8)


def test_tc_search_03_tim_theo_tac_gia(driver, base_url):
    """Tìm "Tolkien" ra ít nhất 1 sách và mọi kết quả đều của Tolkien."""
    page = HomePage(driver, base_url).open("/")
    page.search("Tolkien")
    page.wait_text(SearchResult.COUNT_TEXT, "Tìm thấy")
    assert "Tìm thấy 0" not in page.text_of(SearchResult.COUNT_TEXT), "Không tìm được sách nào theo tên tác giả"
    authors = [e.text for e in driver.find_elements(*SearchResult.AUTHOR_LINES)]
    assert authors and all("Tolkien" in a for a in authors)


def test_tc_search_07_tu_khoa_khong_ton_tai(driver, base_url):
    """Từ khóa không có kết quả: hiện thông báo và nút về trang chủ."""
    page = HomePage(driver, base_url).open("/")
    page.search("zzqqxxkhongtontai")
    page.wait_text(SearchResult.COUNT_TEXT, "Tìm thấy 0 cuốn sách")
    assert page.is_visible(SearchResult.NOT_FOUND)
    page.click(SearchResult.BACK_HOME)
    page.wait_url_matches(r"https?://[^/]+/?$")


def test_tc_search_08_tu_khoa_rong(driver, base_url):
    """Từ khóa rỗng thì không chuyển sang trang kết quả."""
    page = HomePage(driver, base_url).open("/")
    page.search("")
    assert "search=" not in driver.current_url


def test_tc_search_09_chong_xss(driver, base_url):
    """Chuỗi XSS trong ô tìm kiếm không được thực thi, chỉ hiện như chữ."""
    payload = "<img src=x onerror=alert(1)>"
    page = HomePage(driver, base_url).open("/")
    page.search(payload)
    page.wait_text(SearchResult.COUNT_TEXT, "Tìm thấy")
    assert page.accept_alert(timeout=2) is None, "Script trong từ khóa đã bị thực thi!"
    assert payload in page.find(("css selector", "main")).text


def test_tc_search_10_goi_y_khi_dang_go(driver, base_url):
    """Gõ "hob" thì danh sách gợi ý có The Hobbit."""
    page = HomePage(driver, base_url).open("/")
    page.type(Header.SEARCH_INPUT, "hob")
    assert page.is_visible(Header.SUGGESTION_HOBBIT, timeout=8)


def test_tc_search_11_ky_tu_dac_biet(driver, base_url):
    """Ký tự đặc biệt / chuỗi kiểu SQL không làm lỗi trang."""
    page = HomePage(driver, base_url).open("/")
    page.search("' OR 1=1 -- %_&")
    page.wait_text(SearchResult.COUNT_TEXT, "Tìm thấy")
    assert "Lỗi máy chủ" not in page.page_text()


@pytest.mark.parametrize("slug", ["horror", "fantasy", "mystery"])
def test_tc_filter_01_loc_theo_danh_muc(driver, base_url, api, slug):
    """Mở /books?category=<slug> hiện đúng số sách của danh mục (số đếm lấy từ API)."""
    expected = [b for b in api.all_books() if (b.get("Genre") or {}).get("genre_slug") == slug]
    if not expected:
        pytest.skip(f"Không có sách thuộc danh mục {slug}")
    page = HomePage(driver, base_url).open(f"/books?category={slug}")
    page.wait_text(SearchResult.COUNT_TEXT, "Tìm thấy")
    assert f"Tìm thấy {len(expected)} cuốn sách" in page.text_of(SearchResult.COUNT_TEXT)


def test_tc_filter_02_bam_danh_muc_o_trang_chu(driver, base_url):
    """Bấm danh mục Giả Tưởng ở trang chủ thì có ít nhất 1 sách."""
    page = HomePage(driver, base_url).open("/")
    page.click(Home.CATEGORY_FANTASY)
    page.wait_url_matches(r"category=fantasy")
    page.wait_text(SearchResult.COUNT_TEXT, "Tìm thấy")
    assert "Tìm thấy 0" not in page.text_of(SearchResult.COUNT_TEXT)
