from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.locators import AuthLocators, ProfileLocators


class AuthModal(BasePage):
    def is_login_form_visible(self) -> bool:
        return (
            self.is_visible(AuthLocators.EMAIL_INPUT)
            and self.is_visible(AuthLocators.PASSWORD_INPUT)
            and self.is_visible(AuthLocators.FORGOT_LINK)
        )

    def switch_to_register_tab(self) -> None:
        self.click(AuthLocators.REGISTER_TAB)

    def is_register_form_visible(self) -> bool:
        return (
            self.is_visible(AuthLocators.FULL_NAME_INPUT)
            and self.is_visible(AuthLocators.EMAIL_INPUT)
            and self.is_visible(AuthLocators.PASSWORD_INPUT)
        )

    def toggle_show_password(self) -> None:
        self.click(AuthLocators.SHOW_PWD_BTN)

    def get_password_input_type(self) -> str:
        return self.find(AuthLocators.PASSWORD_INPUT).get_attribute("type") or ""

    def fill_login(self, email: str, password: str) -> None:
        self.type_text(AuthLocators.EMAIL_INPUT, email)
        self.type_text(AuthLocators.PASSWORD_INPUT, password)

    def submit_login(self) -> None:
        self.click(AuthLocators.SUBMIT_BTN)

    def login(self, email: str, password: str) -> None:
        self.fill_login(email, password)
        self.submit_login()

    def fill_register(self, full_name: str, email: str, password: str) -> None:
        self.type_text(AuthLocators.FULL_NAME_INPUT, full_name)
        self.type_text(AuthLocators.EMAIL_INPUT, email)
        self.type_text(AuthLocators.PASSWORD_INPUT, password)

    def submit_register(self) -> None:
        self.click(AuthLocators.SUBMIT_BTN)

    def open_forgot_password(self) -> None:
        self.click(AuthLocators.FORGOT_LINK)

    def get_policy_links(self) -> dict[str, str]:
        terms = self.find(AuthLocators.TERMS_LINK).get_attribute("href") or ""
        privacy = self.find(AuthLocators.PRIVACY_LINK).get_attribute("href") or ""
        return {"terms": terms, "privacy": privacy}

    def is_modal_closed(self, timeout: int = 6) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.invisibility_of_element_located(AuthLocators.PASSWORD_INPUT)
            )
            return True
        except Exception:
            return False

    def get_error_or_message(self) -> str:
        toast = self.get_toast_or_alert_text(timeout=4)
        if toast:
            return toast
        return self.get_text(AuthLocators.MODAL)

    def open_profile(self) -> None:
        self.open("/user/profile")

    def open_profile_tab(self, tab_text: str) -> None:
        locator = (By.XPATH, ProfileLocators.TAB_GENERIC.format(tab=tab_text))
        self.click(locator)