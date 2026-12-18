import re

from pages.base_page import BasePage
from pages.locators import CatalogLocators


class CatalogPage(BasePage):
    def get_result_count_text(self) -> str:
        m = re.search(r"Tìm thấy\s+\d+\s+cuốn sách", self.get_body_text())
        return m.group(0) if m else ""

    def parse_result_count(self) -> int:
        m = re.search(r"Tìm thấy\s+(\d+)\s+cuốn sách", self.get_body_text())
        return int(m.group(1)) if m else -1

    def get_book_title(self) -> str:
        return self.get_text(CatalogLocators.BOOK_TITLE)

    def get_book_price_text(self) -> str:
        return self.get_text(CatalogLocators.BOOK_PRICE)

    def is_in_stock(self) -> bool:
        return "còn hàng" in self.get_body_text().lower()

    def is_out_of_stock(self) -> bool:
        return "hết hàng" in self.get_body_text().lower()

    def are_buy_buttons_enabled(self) -> tuple[bool, bool]:
        add_btn = self.find(CatalogLocators.ADD_TO_CART_BTN)
        buy_btn = self.find(CatalogLocators.BUY_NOW_BTN)
        return add_btn.is_enabled(), buy_btn.is_enabled()

    def get_quantity(self) -> int:
        val = self.find(CatalogLocators.QTY_INPUT).get_attribute("value") or "0"
        digits = re.sub(r"[^\d]", "", val)
        return int(digits) if digits else 0

    def is_quantity_readonly(self) -> bool:
        el = self.find(CatalogLocators.QTY_INPUT)
        ro = el.get_attribute("readonly")
        return ro is not None and ro.lower() in ("true", "readonly", "")

    def increase_qty(self, times: int = 1) -> None:
        for _ in range(times):
            self.click(CatalogLocators.QTY_PLUS_BTN)

    def decrease_qty(self, times: int = 1) -> None:
        for _ in range(times):
            self.click(CatalogLocators.QTY_MINUS_BTN)

    def click_add_to_cart(self) -> None:
        self.click(CatalogLocators.ADD_TO_CART_BTN)

    def click_buy_now(self) -> None:
        self.click(CatalogLocators.BUY_NOW_BTN)

    def get_breadcrumb_text(self) -> str:
        return self.get_text(CatalogLocators.BREADCRUMB)

    def click_breadcrumb_home(self) -> None:
        self.click(CatalogLocators.BREADCRUMB_HOME)

    def click_go_home(self) -> None:
        self.click(CatalogLocators.GO_HOME_BTN)