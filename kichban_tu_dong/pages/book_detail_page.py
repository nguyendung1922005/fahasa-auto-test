import re

from pages.base_page import BasePage
from locators import BookDetail as L


class BookDetailPage(BasePage):
    def open_book(self, slug):
        self.open(f"/books/{slug}")
        self.visible(L.STOCK_STATUS)  # chỉ hiện khi dữ liệu sách đã tải xong
        return self

    @property
    def title(self):
        return self.text_of(L.TITLE)

    @property
    def price(self):
        return int(re.sub(r"\D", "", self.text_of(L.PRICE)))

    @property
    def quantity(self):
        return int(self.find(L.QTY).get_attribute("value"))

    def press_plus(self, times=1):
        for _ in range(times):
            self.click(L.PLUS)

    def press_minus(self, times=1):
        for _ in range(times):
            self.click(L.MINUS)
