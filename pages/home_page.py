import re

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.locators import AdminLocators, BlogLocators, HomeLocators


class HomePage(BasePage):
    def open_home(self) -> None:
        self.open("/")

    def is_header_complete(self) -> bool:
        return (
            self.is_visible(HomeLocators.LOGO)
            and self.is_visible(HomeLocators.SEARCH_INPUT)
            and self.is_visible(HomeLocators.CART_ICON)
        )

    def click_logo(self) -> None:
        self.click(HomeLocators.LOGO)

    def hover_account_icon(self) -> None:
        self.hover(HomeLocators.ACCOUNT_ICON)

    def open_login_modal(self) -> None:
        self.hover_account_icon()
        self.click(HomeLocators.LOGIN_MENU_BTN)

    def open_register_modal(self) -> None:
        self.hover_account_icon()
        self.click(HomeLocators.REGISTER_MENU_BTN)

    def click_logout(self) -> None:
        self.hover_account_icon()
        self.click(HomeLocators.LOGOUT_MENU_BTN)

    def search_enter(self, keyword: str) -> None:
        inp = self.find(HomeLocators.SEARCH_INPUT)
        inp.clear()
        inp.send_keys(keyword)
        inp.send_keys(Keys.ENTER)
        self._wait_search_page()

    def search_by_button(self, keyword: str) -> None:
        inp = self.find(HomeLocators.SEARCH_INPUT)
        inp.clear()
        inp.send_keys(keyword)
        self.click(HomeLocators.SEARCH_BUTTON)
        self._wait_search_page()

    def _wait_search_page(self) -> None:
        # Từ khoá rỗng thì trang không chuyển (TC_M3_08), nên chỉ chờ "mềm"
        try:
            self.wait_url_contains("search=", timeout=4)
        except TimeoutException:
            return
        self.wait_for_result_count()

    def type_search_for_autocomplete(self, keyword: str) -> None:
        inp = self.find(HomeLocators.SEARCH_INPUT)
        inp.clear()
        for ch in keyword:
            inp.send_keys(ch)

    def get_autocomplete_items(self) -> list:
        try:
            WebDriverWait(self.driver, 6).until(
                lambda d: len(d.find_elements(*HomeLocators.AUTOCOMPLETE_ITEMS)) > 0
            )
        except TimeoutException:
            return []
        return self.find_all(HomeLocators.AUTOCOMPLETE_ITEMS)

    def get_header_text(self) -> str:
        return self.get_text(HomeLocators.HEADER)

    def get_book_links_on_home(self) -> list:
        return self.find_all((By.CSS_SELECTOR, "a[href^='/books/']"))

    def click_first_book_on_home(self) -> str:
        links = self.get_book_links_on_home()
        assert links, "Không tìm thấy thẻ sách nào trên trang chủ"
        href = links[0].get_attribute("href")
        self.driver.execute_script("arguments[0].click();", links[0])
        return href

    def get_flash_sale_cards(self) -> list:
        return self.find_all(HomeLocators.FLASH_SALE_CARDS)

    def get_countdown_text(self) -> str:
        # Ưu tiên phần tử timer; fallback tìm mẫu HH:MM:SS trên nội dung trang
        txt = self.get_text(HomeLocators.COUNTDOWN_TIMER)
        if re.search(r"\d{1,2}\s*:\s*\d{2}\s*:\s*\d{2}", txt):
            return txt
        m = re.search(r"\d{1,2}\s*:\s*\d{2}\s*:\s*\d{2}", self.get_body_text())
        return m.group(0) if m else ""

    def wait_countdown_changes(self, initial: str, timeout: float = 4.0) -> str:
        WebDriverWait(self.driver, timeout).until(
            lambda d: self.get_countdown_text() not in ("", initial)
        )
        return self.get_countdown_text()

    def click_category_fantasy(self) -> None:
        self.click(HomeLocators.FANTASY_CATEGORY_LINK)

    def click_go_home(self) -> None:
        self.click(HomeLocators.GO_HOME_LINK)

    def open_chatbot(self) -> None:
        self.click(HomeLocators.CHATBOT_TOGGLE)

    def send_chat_message(self, message: str) -> None:
        inp = self.find(HomeLocators.CHATBOT_INPUT)
        inp.clear()
        inp.send_keys(message)
        send = self.find_all(HomeLocators.CHATBOT_SEND)
        if send and send[0].is_displayed() and send[0].is_enabled():
            send[0].click()
        else:
            # Nút gửi bị khoá khi tin nhắn rỗng: thử Enter như người dùng
            inp.send_keys(Keys.ENTER)

    def get_chat_messages_text(self) -> str:
        return self.get_text(HomeLocators.CHATBOT_MESSAGES)

    def is_chat_input_usable(self) -> bool:
        try:
            inp = self.find_clickable(HomeLocators.CHATBOT_INPUT, timeout=5)
            inp.send_keys("ok")
            return "ok" in (inp.get_attribute("value") or "")
        except TimeoutException:
            return False

    def get_blog_cards(self) -> list:
        # Danh sách bài viết tải bất đồng bộ sau khi trang sẵn sàng
        try:
            WebDriverWait(self.driver, 6).until(lambda d: d.find_elements(*BlogLocators.POST_CARDS))
        except TimeoutException:
            return []
        return self.find_all(BlogLocators.POST_CARDS)

    def open_admin_page(self, path: str) -> None:
        self.open(path)

    def get_admin_sidebar_text(self) -> str:
        return self.get_text(AdminLocators.SIDEBAR)