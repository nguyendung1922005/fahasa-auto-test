"""Lớp cha cho mọi trang: các thao tác chung (mở trang, chờ, bấm, nhập, rê chuột, hộp thoại alert)."""
import json
import re

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from locators import Header, AuthModal

TIMEOUT = 10


class BasePage:
    def __init__(self, driver, base_url):
        self.driver = driver
        self.base_url = base_url
        self.wait = WebDriverWait(driver, TIMEOUT)

    # ---------- điều hướng ----------
    def open(self, path="/"):
        self.driver.get(self.base_url + path)
        # Trang là ứng dụng Vue: chờ phần <main> được dựng xong
        self.wait.until(EC.presence_of_element_located(("css selector", "main")))
        return self

    @property
    def path(self):
        return re.sub(r"^https?://[^/]+", "", self.driver.current_url)

    def wait_url_matches(self, pattern, timeout=TIMEOUT):
        WebDriverWait(self.driver, timeout).until(EC.url_matches(pattern))

    # ---------- tìm & thao tác phần tử (luôn chờ tường minh, không dùng time.sleep) ----------
    def find(self, locator):
        return self.wait.until(EC.presence_of_element_located(locator))

    def visible(self, locator, timeout=TIMEOUT):
        return WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(locator))

    def is_visible(self, locator, timeout=3):
        try:
            self.visible(locator, timeout)
            return True
        except TimeoutException:
            return False

    def count(self, locator):
        return len(self.driver.find_elements(*locator))

    def click(self, locator):
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type(self, locator, text):
        el = self.visible(locator)
        el.clear()
        el.send_keys(text)
        return el

    def hover(self, locator):
        ActionChains(self.driver).move_to_element(self.find(locator)).perform()

    def text_of(self, locator):
        return self.visible(locator).text.strip()

    def wait_text(self, locator, text, timeout=TIMEOUT):
        WebDriverWait(self.driver, timeout).until(EC.text_to_be_present_in_element(locator, text))

    def page_text(self):
        return self.driver.find_element("css selector", "body").text

    # ---------- header ----------
    def search(self, keyword, press_enter=True):
        box = self.type(Header.SEARCH_INPUT, keyword)
        if press_enter:
            box.send_keys(Keys.ENTER)
        else:
            self.click(Header.SEARCH_BUTTON)

    def open_login_modal(self):
        self.hover(Header.ACCOUNT_MENU)
        self.click(Header.LOGIN_BUTTON)
        self.visible(AuthModal.LOGIN_SUBMIT)

    # ---------- hộp thoại alert() ----------
    def accept_alert(self, timeout=5):
        """Chờ alert xuất hiện, đọc nội dung rồi bấm OK. Trả về None nếu không có alert."""
        try:
            alert = WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
        except TimeoutException:
            return None
        text = alert.text
        alert.accept()
        return text

    # ---------- nhật ký trình duyệt ----------
    def console_errors(self):
        return [e["message"] for e in self.driver.get_log("browser") if e["level"] == "SEVERE"]

    def requests_sent(self, url_part):
        """Danh sách request mà trang đã gửi có chứa url_part (đọc từ nhật ký mạng của Chrome)."""
        urls = []
        for entry in self.driver.get_log("performance"):
            msg = json.loads(entry["message"])["message"]
            if msg.get("method") == "Network.requestWillBeSent":
                url = msg["params"]["request"]["url"]
                if url_part in url:
                    urls.append(url)
        return urls

    def block_urls(self, *patterns):
        """Chặn request tới các URL (dùng Chrome DevTools Protocol) – để không tạo dữ liệu rác."""
        self.driver.execute_cdp_cmd("Network.enable", {})
        self.driver.execute_cdp_cmd("Network.setBlockedURLs", {"urls": list(patterns)})
