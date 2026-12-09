"""Fixture riêng cho thư mục tests."""
import pytest

from helpers import Api


@pytest.fixture(scope="session")
def api(base_url):
    """Đối tượng gọi API của Sahafa (thư viện requests)."""
    return Api(base_url)
