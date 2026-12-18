import base64
import hashlib
import hmac
import json
import math
import re
from typing import Any, Optional

# Tránh từ đơn như "mysql" vì nhà sách có thể bán sách lập trình chứa từ đó
SQL_ERROR_SIGNATURES = [
    "sql syntax",
    "you have an error in your sql",
    "sqlstate",
    "syntax error at",
    "unclosed quotation",
    "mysql_fetch",
    "pg_query",
    "sqlite3",
    "sequelize",
    "ora-",
    "stack trace",
    "traceback",
]

SENSITIVE_JSON_KEYS = {
    "password",
    "password_hash",
    "hash",
    "salt",
    "jwt_secret",
    "secret",
    "newpassword",
    "new_password",
    "temppassword",
    "temp_password",
    "resetpassword",
    "generatedpassword",
    "matkhau",
    "mat_khau",
}


def _b64url_encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def decode_jwt_payload(token: str) -> dict:
    parts = token.split(".")
    assert len(parts) == 3, f"Token không đúng định dạng JWT (có {len(parts)} phần)"
    padded = parts[1] + "=" * (-len(parts[1]) % 4)
    return json.loads(base64.urlsafe_b64decode(padded).decode("utf-8"))


def forge_jwt_hs256(payload: dict, secret: str) -> str:
    header = _b64url_encode(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    body = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode())
    signing_input = f"{header}.{body}".encode("ascii")
    sig = _b64url_encode(hmac.new(secret.encode("utf-8"), signing_input, hashlib.sha256).digest())
    return f"{header}.{body}.{sig}"


def forge_jwt_none(payload: dict) -> str:
    header = _b64url_encode(json.dumps({"alg": "none", "typ": "JWT"}, separators=(",", ":")).encode())
    body = _b64url_encode(json.dumps(payload, separators=(",", ":")).encode())
    return f"{header}.{body}."


def tamper_jwt_signature(token: str) -> str:
    parts = token.split(".")
    assert len(parts) == 3
    sig = parts[2]
    flipped = "A" if sig[-1] != "A" else "B"
    return f"{parts[0]}.{parts[1]}.{sig[:-1]}{flipped}"


def extract_items(payload: Any) -> list:
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("data", "items", "books", "posts", "orders", "results", "users", "vouchers"):
            val = payload.get(key)
            if isinstance(val, list):
                return val
            if isinstance(val, dict):
                nested = extract_items(val)
                if nested:
                    return nested
    return []


def extract_total(payload: Any) -> int:
    if isinstance(payload, list):
        return len(payload)
    if isinstance(payload, dict):
        meta = payload.get("meta")
        if isinstance(meta, dict) and isinstance(meta.get("total"), (int, float)):
            return int(meta["total"])
        if isinstance(payload.get("total"), (int, float)):
            return int(payload["total"])
    return len(extract_items(payload))


def extract_token(payload: Any) -> Optional[str]:
    if not isinstance(payload, dict):
        return None
    if isinstance(payload.get("token"), str):
        return payload["token"]
    data = payload.get("data")
    if isinstance(data, dict) and isinstance(data.get("token"), str):
        return data["token"]
    return None


def parse_vnd_price(text: str) -> int:
    digits = re.sub(r"[^\d]", "", str(text))
    return int(digits) if digits else 0


def calc_percentile(values: list[float], pct: float = 95.0) -> float:
    if not values:
        return 0.0
    ordered = sorted(values)
    idx = math.ceil((pct / 100.0) * len(ordered)) - 1
    return ordered[max(0, min(idx, len(ordered) - 1))]


def find_sensitive_keys(data: Any, keys: set[str] = SENSITIVE_JSON_KEYS, path: str = "") -> list[tuple[str, Any]]:
    hits: list[tuple[str, Any]] = []
    if isinstance(data, dict):
        for k, v in data.items():
            cur = f"{path}.{k}" if path else str(k)
            if str(k).lower() in keys and v not in (None, "", False):
                hits.append((cur, v))
            hits.extend(find_sensitive_keys(v, keys, cur))
    elif isinstance(data, list):
        for idx, item in enumerate(data):
            hits.extend(find_sensitive_keys(item, keys, f"{path}[{idx}]"))
    return hits


def assert_no_sql_leak(response_text: str) -> None:
    lower = response_text.lower()
    for sig in SQL_ERROR_SIGNATURES:
        assert sig not in lower, f"Phát hiện dấu hiệu lộ lỗi SQL/server: '{sig}'"