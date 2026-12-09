"""KBA-05 – Kiểm thử API sách và đăng nhập (thư viện requests, không mở trình duyệt)."""
import time

import pytest


def test_tc_api_01_danh_sach_sach(api):
    """GET /api/books: 200, success=true, mỗi sách có đủ trường chính."""
    res = api.get("/books")
    assert res.status_code == 200
    body = res.json()
    assert body["success"] is True and len(body["data"]) > 0
    for b in body["data"]:
        assert isinstance(b["book_id"], int) and b["book_title"] and b["book_slug"]
        assert isinstance(b["price"], (int, float))


def test_tc_api_02_tham_so_limit(api):
    """limit=4 trả về không quá 4 sách."""
    assert len(api.get("/books?limit=4").json()["data"]) <= 4


def test_tc_api_03_sap_xep_theo_luot_ban(api):
    """sort=total_sold&order=DESC trả về lượt bán giảm dần."""
    sold = [b["total_sold"] for b in api.get("/books?sort=total_sold&order=DESC&limit=10").json()["data"]]
    assert sold == sorted(sold, reverse=True)


def test_tc_api_04_tim_kiem(api):
    """search=hobbit: mọi kết quả có tên chứa "hobbit"."""
    data = api.get("/books?search=hobbit").json()["data"]
    assert data and all("hobbit" in b["book_title"].lower() for b in data)


def test_tc_api_05_danh_muc_slug_duy_nhat(api):
    """GET /api/books/genres: có dữ liệu, slug không trùng."""
    slugs = [g["genre_slug"] for g in api.get("/books/genres").json()["data"]]
    assert slugs and len(set(slugs)) == len(slugs)


def test_tc_api_06_chi_tiet_sach(api):
    """GET /api/books/the-hobbit: đúng sách, tồn kho >= 0, có tác giả."""
    res = api.get("/books/the-hobbit")
    assert res.status_code == 200
    data = res.json()["data"]
    assert data["book_title"] == "The Hobbit"
    assert data["stock_quantity"] >= 0
    assert data["Author"]["author_name"]


def test_tc_api_07_slug_khong_ton_tai(api):
    """Slug không tồn tại trả về 404."""
    assert api.get("/books/khong-ton-tai-abc123").status_code == 404


@pytest.mark.parametrize("slug", ["horror", "fantasy"])
def test_tc_api_08_loc_danh_muc_khong_loi_may_chu(api, slug):
    """Lọc category không được trả lỗi máy chủ."""
    res = api.get(f"/books?category={slug}")
    assert res.status_code == 200, res.text


def test_tc_api_09_dang_nhap_sai(api):
    """Đăng nhập sai: 400/401, success=false, có thông báo."""
    res = api.post("/auth/login", json={"email": "khongtontai_autotest@example.com", "password": "SaiMatKhau123"})
    assert res.status_code in (400, 401)
    body = res.json()
    assert body["success"] is False and body["message"]


def test_tc_api_10_dang_nhap_thieu_truong(api):
    """Body rỗng: lỗi 4xx, không phải 5xx."""
    assert 400 <= api.post("/auth/login", json={}).status_code < 500


def test_tc_api_11_flash_sale_gia_hop_ly(api):
    """Flash sale: giá bán không lớn hơn giá gốc."""
    for b in api.get("/books/flash-sale").json()["data"]:
        assert b["price"] <= b["oldPrice"], b["title"]


def test_tc_api_12_thoi_gian_phan_hoi(api):
    """GET /api/books?limit=10 phản hồi dưới 2 giây."""
    start = time.perf_counter()
    api.get("/books?limit=10")
    assert time.perf_counter() - start < 2
