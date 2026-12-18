import os
from dotenv import load_dotenv

load_dotenv()


def _as_bool(value: str, default: bool = False) -> bool:
    if value is None:
        return default
    return value.strip().lower() in ("1", "true", "yes", "on")


class Config:
    BASE_URL: str = os.getenv("BASE_URL", "https://sahafa.dungcan.id.vn").rstrip("/")
    API_URL: str = os.getenv("API_URL", f"{BASE_URL}/api").rstrip("/")

    ADMIN_EMAIL: str = os.getenv("ADMIN_EMAIL", "admin@sahafa.com")
    ADMIN_PASSWORD: str = os.getenv("ADMIN_PASSWORD", "123456")
    STAFF_EMAIL: str = os.getenv("STAFF_EMAIL", "staff@sahafa.com")
    STAFF_PASSWORD: str = os.getenv("STAFF_PASSWORD", "123456")
    CUSTOMER_EMAIL: str = os.getenv("CUSTOMER_EMAIL", "user@sahafa.com")
    CUSTOMER_PASSWORD: str = os.getenv("CUSTOMER_PASSWORD", "123456")
    CUSTOMER2_EMAIL: str = os.getenv("CUSTOMER2_EMAIL", "")
    CUSTOMER2_PASSWORD: str = os.getenv("CUSTOMER2_PASSWORD", "")

    QA_RESET_EMAIL: str = os.getenv("QA_RESET_EMAIL", "qa_reset@sahafa.com")
    QA_PWD_EMAIL: str = os.getenv("QA_PWD_EMAIL", "qa_pwd@sahafa.com")
    QA_PWD_PASSWORD: str = os.getenv("QA_PWD_PASSWORD", "123456")
    QA_FLOW_EMAIL: str = os.getenv("QA_FLOW_EMAIL", "qa_flow@sahafa.com")

    BOOK_SLUG_IN_STOCK: str = os.getenv("BOOK_SLUG_IN_STOCK", "the-hobbit")
    BOOK_SLUG_OUT_OF_STOCK: str = os.getenv("BOOK_SLUG_OUT_OF_STOCK", "sach-het")

    VOUCHER_FIX50: str = os.getenv("VOUCHER_FIX50", "FIX50")
    VOUCHER_PCT10: str = os.getenv("VOUCHER_PCT10", "PCT10")
    VOUCHER_EXPIRED: str = os.getenv("VOUCHER_EXPIRED", "EXPIRED")
    VOUCHER_FUTURE: str = os.getenv("VOUCHER_FUTURE", "FUTURE")
    VOUCHER_FULL: str = os.getenv("VOUCHER_FULL", "FULL")
    VOUCHER_MIN300: str = os.getenv("VOUCHER_MIN300", "MIN300")
    VOUCHER_LIM1: str = os.getenv("VOUCHER_LIM1", "LIM1")
    VOUCHER_BIG: str = os.getenv("VOUCHER_BIG", "BIG")
    VOUCHER_QA10: str = os.getenv("VOUCHER_QA10", "QA10")

    DEFAULT_WAIT_SEC: int = int(os.getenv("DEFAULT_WAIT_SEC", "10"))
    MAX_DOM_CONTENT_LOADED_MS: int = int(os.getenv("MAX_DOM_CONTENT_LOADED_MS", "5000"))
    MAX_API_RESPONSE_MS: int = int(os.getenv("MAX_API_RESPONSE_MS", "2000"))
    MAX_BASELINE_P95_MS: int = int(os.getenv("MAX_BASELINE_P95_MS", "500"))

    LOAD_LOGIN_CONCURRENCY: int = int(os.getenv("LOAD_LOGIN_CONCURRENCY", "30"))
    LOAD_BROWSE_CONCURRENCY: int = int(os.getenv("LOAD_BROWSE_CONCURRENCY", "30"))
    LOAD_WEBHOOK_CONCURRENCY: int = int(os.getenv("LOAD_WEBHOOK_CONCURRENCY", "30"))
    LOAD_ORDER_RACE_CONCURRENCY: int = int(os.getenv("LOAD_ORDER_RACE_CONCURRENCY", "20"))

    TEST_QR_ORDER_ID: str = os.getenv("TEST_QR_ORDER_ID", "")
    TEST_QR_ORDER_AMOUNT: int = int(os.getenv("TEST_QR_ORDER_AMOUNT", "0"))

    HEADLESS: bool = _as_bool(os.getenv("HEADLESS", "false"))