"""Hàm dùng chung cho các bài kiểm thử: gọi API Sahafa và đọc tệp dữ liệu kiểm thử."""
import csv
import os

import requests

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "du_lieu")


class Api:
    def __init__(self, base_url):
        self.base = base_url + "/api"
        self.s = requests.Session()

    def get(self, path, **kw):
        return self.s.get(self.base + path, timeout=15, **kw)

    def post(self, path, **kw):
        return self.s.post(self.base + path, timeout=15, **kw)

    def all_books(self):
        return self.get("/books?limit=1000").json()["data"]


def read_csv(name):
    """Đọc một tệp dữ liệu kiểm thử trong thư mục du_lieu/."""
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))
