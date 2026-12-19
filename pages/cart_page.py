from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException, TimeoutException
from selenium.webdriver.support.ui import Select, WebDriverWait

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

    def use_new_empty_address(self) -> bool:
        """Chọn "-- Nhập địa chỉ mới --" và xoá trắng form địa chỉ.

        Trang checkout tự điền địa chỉ mặc định của tài khoản, nên nếu bấm "ĐẶT HÀNG" ngay sẽ
        tạo đơn thật. Trả về True chỉ khi cả 3 ô bắt buộc đã thực sự rỗng.
        """
        fields = (CheckoutLocators.FULL_NAME_INPUT, CheckoutLocators.PHONE_INPUT, CheckoutLocators.DETAIL_INPUT)
        self.find(CheckoutLocators.FULL_NAME_INPUT)  # chờ form địa chỉ hiện

        def _all_empty(_d) -> bool:
            # Danh sách địa chỉ tải bất đồng bộ và Vue vẽ lại form -> làm lại từ đầu mỗi lần,
            # bỏ qua phần tử "stale"
            try:
                selects = self.driver.find_elements(*CheckoutLocators.ADDRESS_SELECT)
                if selects and self.driver.execute_script("return arguments[0].selectedIndex", selects[0]) != 0:
                    Select(selects[0]).select_by_index(0)
                    return False
                values = []
                for loc in fields:
                    el = self.driver.find_element(*loc)
                    if (el.get_attribute("value") or "").strip():
                        self.driver.execute_script(
                            "arguments[0].value='';"
                            "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));",
                            el,
                        )
                    values.append((el.get_attribute("value") or "").strip())
                return all(v == "" for v in values)
            except (StaleElementReferenceException, NoSuchElementException):
                return False

        try:
            WebDriverWait(self.driver, 5, poll_frequency=0.3).until(_all_empty)
            return True
        except TimeoutException:
            return False

    def click_place_order(self) -> None:
        self.click(CheckoutLocators.PLACE_ORDER_BTN)