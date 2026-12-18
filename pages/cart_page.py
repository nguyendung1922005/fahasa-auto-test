from pages.base_page import BasePage
from pages.locators import CartLocators, CheckoutLocators


class CartPage(BasePage):
    def open_cart(self) -> None:
        self.open("/cart")

    def is_cart_empty(self) -> bool:
        body = self.get_body_text().lower()
        return "trống" in body or "0 sản phẩm" in body

    def get_cart_item_rows(self) -> list:
        return self.find_all(CartLocators.ITEM_ROWS)

    def click_shop_now(self) -> None:
        self.click(CartLocators.SHOP_NOW_BTN)

    def click_proceed_checkout(self) -> None:
        self.click(CartLocators.PROCEED_CHECKOUT_BTN)

    def open_checkout(self) -> None:
        self.open("/checkout")

    def count_required_markers(self) -> int:
        return len(self.find_all(CheckoutLocators.REQUIRED_MARKS))

    def apply_voucher(self, code: str) -> None:
        self.type_text(CheckoutLocators.VOUCHER_INPUT, code)
        self.click(CheckoutLocators.APPLY_VOUCHER_BTN)

    def is_voucher_input_disabled(self) -> bool:
        el = self.find(CheckoutLocators.VOUCHER_INPUT)
        return not el.is_enabled()

    def fill_checkout_address(self, full_name: str, phone: str, detail: str) -> None:
        self.type_text(CheckoutLocators.FULL_NAME_INPUT, full_name)
        self.type_text(CheckoutLocators.PHONE_INPUT, phone)
        self.type_text(CheckoutLocators.DETAIL_INPUT, detail)

    def click_place_order(self) -> None:
        self.click(CheckoutLocators.PLACE_ORDER_BTN)