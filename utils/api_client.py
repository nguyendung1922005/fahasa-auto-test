import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Any, Callable, Optional

import requests

from utils.config import Config
from utils.data_helpers import calc_percentile, extract_items


@dataclass
class ApiResponse:
    status_code: int
    elapsed_ms: float
    text: str
    headers: dict
    json_data: Any = None
    error: Optional[str] = None


class SahafaApiClient:
    def __init__(
        self,
        base_url: str = Config.API_URL,
        token: Optional[str] = None,
        timeout: int = 15,
    ):
        self.base_url = base_url.rstrip("/")
        self.token = token
        self.timeout = timeout
        self.session = requests.Session()

    def with_token(self, token: Optional[str]) -> "SahafaApiClient":
        return SahafaApiClient(base_url=self.base_url, token=token, timeout=self.timeout)

    def _build_url(self, path: str) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            return path
        if not path.startswith("/"):
            path = "/" + path
        return f"{self.base_url}{path}"

    def request(self, method: str, path: str, **kwargs) -> ApiResponse:
        headers = dict(kwargs.pop("headers", {}) or {})
        use_auth = kwargs.pop("use_auth", True)
        if use_auth and self.token and "Authorization" not in headers:
            headers["Authorization"] = f"Bearer {self.token}"

        url = self._build_url(path)
        timeout = kwargs.pop("timeout", self.timeout)
        t0 = time.perf_counter()
        try:
            resp = self.session.request(method, url, headers=headers, timeout=timeout, **kwargs)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            try:
                data = resp.json()
            except ValueError:
                data = None
            return ApiResponse(
                status_code=resp.status_code,
                elapsed_ms=elapsed_ms,
                text=resp.text,
                headers=dict(resp.headers),
                json_data=data,
            )
        except requests.RequestException as exc:
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return ApiResponse(
                status_code=0,
                elapsed_ms=elapsed_ms,
                text="",
                headers={},
                json_data=None,
                error=str(exc),
            )

    def get(self, path: str, **kwargs) -> ApiResponse:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs) -> ApiResponse:
        return self.request("POST", path, **kwargs)

    def put(self, path: str, **kwargs) -> ApiResponse:
        return self.request("PUT", path, **kwargs)

    def delete(self, path: str, **kwargs) -> ApiResponse:
        return self.request("DELETE", path, **kwargs)

    def login(self, email: str, password: str) -> ApiResponse:
        return self.post("/auth/login", json={"email": email, "password": password}, use_auth=False)

    def get_books(self, **params) -> ApiResponse:
        return self.get("/books", params=params or None)

    def get_book(self, slug_or_id: Any) -> ApiResponse:
        return self.get(f"/books/{slug_or_id}")

    def get_flash_sale(self) -> ApiResponse:
        return self.get("/books/flash-sale")

    def get_genres(self) -> ApiResponse:
        return self.get("/books/genres")

    def get_posts(self) -> ApiResponse:
        return self.get("/posts")

    def get_vouchers(self) -> ApiResponse:
        return self.get("/vouchers")

    def get_cart(self) -> ApiResponse:
        return self.get("/cart")

    def add_to_cart(self, book_id: Any, quantity: Any) -> ApiResponse:
        return self.post("/cart/add", json={"book_id": book_id, "quantity": quantity})

    def get_my_orders(self) -> ApiResponse:
        return self.get("/orders/my-orders")

    def clear_cart(self) -> None:
        resp = self.get_cart()
        if resp.status_code != 200:
            return
        items = extract_items(resp.json_data)
        for item in items:
            item_id = item.get("cart_item_id") or item.get("id") or item.get("item_id")
            if item_id is not None:
                self.delete(f"/cart/item/{item_id}")

    @staticmethod
    def send_concurrent(
        task_fn: Callable[[int], ApiResponse],
        count: int,
        use_barrier: bool = True,
        barrier_timeout: float = 15.0,
    ) -> list[ApiResponse]:
        """Bắn đồng thời `count` request bằng ThreadPoolExecutor + Barrier.
        Mỗi worker tự tạo SahafaApiClient/Session riêng để đảm bảo thread-safe.
        """
        barrier = threading.Barrier(count) if (use_barrier and count > 1) else None

        def _runner(idx: int) -> ApiResponse:
            if barrier is not None:
                try:
                    barrier.wait(timeout=barrier_timeout)
                except threading.BrokenBarrierError:
                    pass
            return task_fn(idx)

        results: list[ApiResponse] = []
        with ThreadPoolExecutor(max_workers=count) as pool:
            futures = [pool.submit(_runner, i) for i in range(count)]
            for fut in as_completed(futures):
                results.append(fut.result())
        return results


def summarize_load_results(results: list[ApiResponse]) -> dict:
    statuses = Counter(r.status_code for r in results)
    latencies = [r.elapsed_ms for r in results if r.elapsed_ms >= 0]
    err_5xx = sum(1 for r in results if 500 <= r.status_code < 600)
    network_errors = sum(1 for r in results if r.status_code == 0)
    total = len(results)
    return {
        "total": total,
        "status_counts": dict(statuses),
        "err_5xx": err_5xx,
        "network_errors": network_errors,
        "min_ms": min(latencies) if latencies else 0.0,
        "avg_ms": (sum(latencies) / len(latencies)) if latencies else 0.0,
        "p95_ms": calc_percentile(latencies, 95),
        "max_ms": max(latencies) if latencies else 0.0,
        "error_rate_pct": ((err_5xx + network_errors) / total * 100.0) if total else 0.0,
    }