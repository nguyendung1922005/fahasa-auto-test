from pages.base_page import BasePage
from locators import AuthModal as L


class AuthModal(BasePage):
    def login(self, email, password):
        self.type(L.EMAIL, email)
        self.type(L.PASSWORD, password)
        self.click(L.LOGIN_SUBMIT)

    def switch_to_register(self):
        tab = next(b for b in self.driver.find_elements(*L.REGISTER_TAB) if b.is_displayed())
        tab.click()
        self.visible(L.FULL_NAME)

    def register(self, name, email, password):
        self.type(L.FULL_NAME, name)
        self.type(L.EMAIL, email)
        self.type(L.REG_PASSWORD, password)
        self.click(L.REGISTER_SUBMIT)

    def validation_message(self, locator):
        """Thông báo kiểm tra dữ liệu của trình duyệt (HTML5). Chuỗi rỗng = hợp lệ."""
        return self.find(locator).get_attribute("validationMessage")
