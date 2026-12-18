import random
import pytest

from utils.api_client import SahafaApiClient, summarize_load_results
from utils.config import Config
from utils.data_helpers import (
    assert_no_sql_leak,
    calc_percentile,
    extract_items,
    extract_token,
    extract_total,
    find_sensitive_keys,
    forge_jwt_hs256,
    forge_jwt_none,
    tamper_jwt_signature,
)


# ======================= PHẦN A: API CƠ BẢN (TC_M7_01 -> TC_M7_12) =======================

@pytest.mark.m7
@pytest.mark.api
@pytest.mark.smoke
def test_TC_M7_01_get_books_valid_schema(api):
    resp = api.get_books()
    assert resp.status_code == 200
    assert resp.json_data.get("success") is True
    books = extract_items(resp.json_data)
    assert len(books) > 0
    sample = books[0]
    for field in ("book_id", "book_title", "book_slug", "price"):
        assert field in sample
    meta = resp.json_data.get("meta", {})
    for m_field in ("total", "page", "limit", "totalPages"):
        assert m_field in meta


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_02_books_limit_param(api):
    resp = api.get_books(limit=4)
    assert resp.status_code == 200
    assert len(extract_items(resp.json_data)) <= 4
    assert int(resp.json_data.get("meta", {}).get("limit", -1)) == 4


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_03_books_sort_total_sold_desc(api):
    resp = api.get_books(sort="total_sold", order="DESC", limit=10)
    assert resp.status_code == 200
    sold = [int(b.get("total_sold", 0)) for b in extract_items(resp.json_data)]
    assert sold == sorted(sold, reverse=True)


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_04_books_search_param(api):
    resp = api.get_books(search="hobbit")
    assert resp.status_code == 200
    books = extract_items(resp.json_data)
    assert books
    assert all("hobbit" in (b.get("book_title", "")).lower() for b in books)


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_05_genres_unique_slugs(api):
    resp = api.get_genres()
    assert resp.status_code == 200
    genres = extract_items(resp.json_data)
    assert genres
    slugs = [g.get("genre_slug") for g in genres]
    assert len(slugs) == len(set(slugs))


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_06_book_detail_by_slug(api):
    resp = api.get_book(Config.BOOK_SLUG_IN_STOCK)
    assert resp.status_code == 200
    book = resp.json_data.get("data", resp.json_data)
    assert book.get("book_title") == "The Hobbit"
    assert int(book.get("stock_quantity", -1)) >= 0


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_07_book_invalid_slug_404(api):
    resp = api.get_book("khong-ton-tai-abc123")
    assert resp.status_code == 404


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.parametrize("cat", ["horror", "fantasy"])
def test_TC_M7_08_filter_category_no_5xx(api, cat):
    resp = api.get_books(category=cat)
    assert resp.status_code == 200


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_09_login_invalid_returns_400_401(api):
    resp = api.login("khongtontai_autotest@example.com", "SaiMatKhau123")
    assert resp.status_code in (400, 401)
    assert isinstance(resp.json_data, dict)
    assert resp.json_data.get("success") is False


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_10_login_empty_body_4xx(api):
    resp = api.post("/auth/login", json={})
    assert 400 <= resp.status_code < 500


@pytest.mark.m7
@pytest.mark.api
def test_TC_M7_11_flash_sale_price_le_old_price(api):
    resp = api.get_flash_sale()
    assert resp.status_code == 200
    for b in extract_items(resp.json_data):
        if b.get("oldPrice") is not None:
            assert float(b["price"]) <= float(b["oldPrice"])


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.performance
def test_TC_M7_12_books_response_under_2s(api):
    resp = api.get_books(limit=10)
    assert resp.status_code == 200
    assert resp.elapsed_ms < Config.MAX_API_RESPONSE_MS, f"Latency quá cao: {resp.elapsed_ms:.1f} ms"


# ======================= PHẦN B: BẢO MẬT (TC_M7_13 -> TC_M7_46) =======================

@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
@pytest.mark.parametrize(
    "path",
    ["/cart", "/orders/my-orders", "/addresses", "/users/profile", "/auth/me"],
)
def test_TC_M7_13_private_endpoints_require_token_401(api, path):
    resp = api.get(path)
    assert resp.status_code == 401


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_14_invalid_or_tampered_jwt_403(api, customer_token):
    assert api.with_token("abc.def.ghi").get("/auth/me").status_code == 403
    assert api.with_token(tamper_jwt_signature(customer_token)).get("/auth/me").status_code == 403


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
@pytest.mark.parametrize(
    "method,path",
    [
        ("GET", "/orders/admin"),
        ("GET", "/vouchers/admin"),
        ("GET", "/payment/transactions"),
        ("POST", "/users"),
        ("POST", "/posts"),
    ],
)
def test_TC_M7_16_customer_blocked_from_admin_endpoints(customer_api, method, path):
    resp = customer_api.request(method, path, json={} if method == "POST" else None)
    assert resp.status_code == 403


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_17_employee_rbac_users_vs_orders(employee_api):
    assert employee_api.post("/users", json={}).status_code == 403
    assert employee_api.put("/users/999999", json={}).status_code == 403
    assert employee_api.delete("/users/999999").status_code == 403
    assert employee_api.get("/orders/admin").status_code == 200
    assert employee_api.get("/users").status_code == 200


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
@pytest.mark.parametrize(
    "method,path",
    [
        ("POST", "/books"),
        ("PUT", "/books/999999"),
        ("DELETE", "/books/999999"),
        ("POST", "/books/authors"),
        ("POST", "/books/genres"),
        ("POST", "/books/import"),
        ("GET", "/stats/dashboard?period=year"),
    ],
)
def test_TC_M7_18_to_20_admin_write_and_stats_require_auth(api, method, path):
    resp = api.request(method, path, json={} if method in ("POST", "PUT") else None)
    assert resp.status_code == 401, f"Nghi vấn bug quyền trên {method} {path}: HTTP {resp.status_code}"


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_21_fake_order_endpoint_blocked_for_customer(customer_api):
    resp = customer_api.post("/orders/admin/fake", json={})
    assert resp.status_code in (403, 404)


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_26_default_jwt_secret_rejected(api):
    forged = forge_jwt_hs256({"user_id": 1, "role": "admin"}, "sahafa_secret_key")
    resp = api.with_token(forged).get("/users")
    assert resp.status_code in (401, 403), "LỖ HỔNG NGHIÊM TRỌNG: server đang dùng JWT secret mặc định!"


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
@pytest.mark.parametrize("bad_sort", ["khong_co_cot", "book_id;DROP TABLE BOOKS--"])
def test_TC_M7_27_sort_sqli_safe(api, bad_sort):
    resp = api.get_books(sort=bad_sort)
    assert resp.status_code < 500
    assert_no_sql_leak(resp.text)


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_28_search_and_category_sqli(api):
    base_total = extract_total(api.get_books().json_data)
    r_search = api.get_books(search="' OR '1'='1")
    assert r_search.status_code == 200
    assert_no_sql_leak(r_search.text)
    assert extract_total(r_search.json_data) < base_total or len(extract_items(r_search.json_data)) == 0

    r_cat = api.get_books(category="' UNION SELECT 1--")
    assert r_cat.status_code != 500
    assert_no_sql_leak(r_cat.text)


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_31_security_headers_and_no_stack_trace(api):
    resp = api.get_books()
    headers_lc = {k.lower(): v for k, v in resp.headers.items()}
    assert "x-powered-by" not in headers_lc, f"Lộ X-Powered-By: {headers_lc.get('x-powered-by')}"
    assert headers_lc.get("x-content-type-options", "").lower() == "nosniff"

    bad = api.post("/auth/login", data="{", headers={"Content-Type": "application/json"})
    assert bad.status_code in (400, 422)
    assert_no_sql_leak(bad.text)


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
@pytest.mark.parametrize(
    "path",
    [
        f"{Config.BASE_URL}/uploads/../.env",
        f"{Config.BASE_URL}/uploads/%2e%2e%2fpackage.json",
        f"{Config.BASE_URL}/.env",
        f"{Config.BASE_URL}/package.json",
        f"{Config.BASE_URL}/.git/config",
    ],
)
def test_TC_M7_36_path_traversal_blocked(api, path):
    resp = api.get(path)
    assert resp.status_code in (400, 403, 404)


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_37_no_sensitive_fields_in_responses(customer_api, admin_api):
    for resp in (
        customer_api.get("/auth/me"),
        admin_api.get("/users"),
        admin_api.get("/orders/admin"),
    ):
        assert resp.status_code == 200
        leaks = find_sensitive_keys(resp.json_data)
        assert not leaks, f"Rò rỉ trường nhạy cảm trong JSON: {leaks}"


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_39_jwt_alg_none_rejected(api):
    forged_none = forge_jwt_none({"user_id": 1, "role": "admin"})
    assert api.with_token(forged_none).get("/users").status_code in (401, 403)


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_42_cors_blocks_evil_origin(api, customer_token):
    resp = api.with_token(customer_token).get("/auth/me", headers={"Origin": "https://evil.example"})
    acao = resp.headers.get("Access-Control-Allow-Origin", "")
    assert acao != "https://evil.example", "LỖ HỔNG CORS: phản chiếu Origin lạ!"


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_43_http_redirects_to_https(api):
    http_url = Config.BASE_URL.replace("https://", "http://") + "/"
    resp = api.get(http_url, allow_redirects=False)
    assert resp.status_code in (301, 302, 307, 308)
    assert resp.headers.get("Location", "").startswith("https://")


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_44_clickjacking_headers(api):
    resp = api.get(f"{Config.BASE_URL}/")
    xfo = resp.headers.get("X-Frame-Options", "").upper()
    csp = resp.headers.get("Content-Security-Policy", "").lower()
    assert xfo in ("DENY", "SAMEORIGIN") or "frame-ancestors" in csp


@pytest.mark.m7
@pytest.mark.api
@pytest.mark.security
def test_TC_M7_46_malformed_json_and_wrong_content_type(api):
    resp = api.post("/auth/login", data="{", headers={"Content-Type": "text/plain"})
    assert 400 <= resp.status_code < 500
    assert_no_sql_leak(resp.text)


# ======================= PHẦN C: CHỊU TẢI & ĐỒNG THỜI (30 REQ CÙNG LÚC) =======================

@pytest.mark.m7
@pytest.mark.load
@pytest.mark.performance
def test_TC_M7_48_baseline_api_latency(api):
    endpoints = ["/books?limit=10", "/books/flash-sale", "/books/genres", f"/books/{Config.BOOK_SLUG_IN_STOCK}"]
    for ep in endpoints:
        latencies = []
        for _ in range(20):
            r = api.get(ep)
            assert r.status_code == 200, f"{ep} lỗi HTTP {r.status_code}"
            latencies.append(r.elapsed_ms)
        p95 = calc_percentile(latencies, 95)
        avg = sum(latencies) / len(latencies)
        print(f"[TC_M7_48] {ep} | avg={avg:.1f}ms | p95={p95:.1f}ms")
        assert p95 < Config.MAX_BASELINE_P95_MS, f"{ep} vượt ngưỡng p95 {Config.MAX_BASELINE_P95_MS}ms: {p95:.1f}ms"


@pytest.mark.m7
@pytest.mark.load
def test_TC_M7_49_concurrent_browse_30_requests():
    n = Config.LOAD_BROWSE_CONCURRENCY
    paths = ["/books?limit=10", "/books/flash-sale", "/books/genres", f"/books/{Config.BOOK_SLUG_IN_STOCK}"]

    def _worker(idx: int):
        client = SahafaApiClient()
        return client.get(paths[idx % len(paths)])

    results = SahafaApiClient.send_concurrent(_worker, count=n, use_barrier=True)
    summary = summarize_load_results(results)
    print(f"[TC_M7_49] Browse {n} concurrent -> {summary}")
    assert summary["err_5xx"] == 0, f"Có lỗi 5xx: {summary}"
    assert summary["error_rate_pct"] < 1.0
    assert summary["p95_ms"] < Config.MAX_API_RESPONSE_MS


@pytest.mark.m7
@pytest.mark.load
@pytest.mark.security
def test_TC_M7_30_bruteforce_30_wrong_logins_same_time():
    """Bắn 30 phát login sai bằng email giả để không khóa nhầm tài khoản dùng chung."""
    n = Config.LOAD_LOGIN_CONCURRENCY

    def _worker(idx: int):
        client = SahafaApiClient()
        return client.login(f"bruteforce_qa_{idx}@example.com", "SaiMatKhau123")

    results = SahafaApiClient.send_concurrent(_worker, count=n, use_barrier=True)
    summary = summarize_load_results(results)
    print(f"[TC_M7_30] Brute-force {n} wrong logins -> {summary}")
    assert summary["err_5xx"] == 0
    assert 429 in summary["status_counts"], (
        f"Nghi vấn bug TC_M7_30: không thấy giới hạn 429 khi gửi {n} lần sai ({summary['status_counts']})"
    )


@pytest.mark.m7
@pytest.mark.load
def test_TC_M7_54_concurrent_30_login_requests():
    """Theo yêu cầu nhóm: bắn đồng thời 30 request POST /api/auth/login cùng một thời điểm."""
    n = Config.LOAD_LOGIN_CONCURRENCY

    def _worker(idx: int):
        client = SahafaApiClient()
        return client.login(Config.CUSTOMER_EMAIL, Config.CUSTOMER_PASSWORD)

    results = SahafaApiClient.send_concurrent(_worker, count=n, use_barrier=True)
    summary = summarize_load_results(results)
    print(f"[TC_M7_54] {n} concurrent VALID logins -> {summary}")
    assert summary["err_5xx"] == 0, f"Phát sinh 5xx khi bắn {n} req đăng nhập: {summary}"
    assert summary["network_errors"] == 0
    for r in results:
        assert r.status_code == 200 and extract_token(r.json_data), (
            f"Đăng nhập hợp lệ thất bại: HTTP {r.status_code}"
        )
    assert summary["p95_ms"] < 3000.0, f"p95 login vượt 3000ms: {summary['p95_ms']:.1f}ms"


@pytest.mark.m7
@pytest.mark.load
def test_TC_M7_54_mixed_30_login_requests_80_20():
    """Biến thể TC_M7_54 bước 2: 30 req cùng lúc (80% mật khẩu đúng, 20% sai)."""
    n = Config.LOAD_LOGIN_CONCURRENCY
    invalid_count = max(1, int(n * 0.2))
    flags = [True] * (n - invalid_count) + [False] * invalid_count
    random.Random(42).shuffle(flags)

    def _worker(idx: int):
        client = SahafaApiClient()
        pwd = Config.CUSTOMER_PASSWORD if flags[idx] else "SaiMatKhau@999"
        return client.login(Config.CUSTOMER_EMAIL, pwd)

    results = SahafaApiClient.send_concurrent(_worker, count=n, use_barrier=True)
    summary = summarize_load_results(results)
    print(f"[TC_M7_54 mixed 80/20] {n} concurrent logins -> {summary}")
    assert summary["err_5xx"] == 0
    assert summary["network_errors"] == 0


@pytest.mark.m7
@pytest.mark.load
@pytest.mark.destructive
def test_TC_M7_58_concurrent_30_duplicate_sepay_webhooks():
    if not Config.TEST_QR_ORDER_ID or Config.TEST_QR_ORDER_AMOUNT <= 0:
        pytest.skip("Cần cấu hình TEST_QR_ORDER_ID và TEST_QR_ORDER_AMOUNT trong .env")
    n = Config.LOAD_WEBHOOK_CONCURRENCY

    def _worker(idx: int):
        client = SahafaApiClient()
        return client.post(
            "/payment/sepay-webhook",
            json={
                "content": f"SAHAFA {Config.TEST_QR_ORDER_ID}",
                "transferAmount": Config.TEST_QR_ORDER_AMOUNT,
            },
        )

    results = SahafaApiClient.send_concurrent(_worker, count=n, use_barrier=True)
    summary = summarize_load_results(results)
    print(f"[TC_M7_58] {n} duplicate webhooks -> {summary}")
    assert summary["err_5xx"] == 0
    assert all(r.status_code == 200 for r in results)


@pytest.mark.m7
@pytest.mark.load
def test_TC_M7_60_heavy_limit_query():
    n = 10

    def _worker(idx: int):
        return SahafaApiClient().get_books(limit=100000)

    results = SahafaApiClient.send_concurrent(_worker, count=n, use_barrier=True)
    summary = summarize_load_results(results)
    print(f"[TC_M7_60] limit=100000 x{n} -> {summary}")
    assert summary["err_5xx"] == 0
    assert summary["p95_ms"] < 3000.0