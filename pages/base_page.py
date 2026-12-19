from typing import Optional

import re

from selenium.common.exceptions import (
    NoAlertPresentException,
    TimeoutException,
    UnexpectedAlertPresentException,
)
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.locators import AuthLocators
from utils.config import Config


class BasePage:
    def __init__(self, driver, timeout: Optional[int] = None):
        self.driver = driver
        self.timeout = timeout if timeout is not None else Config.DEFAULT_WAIT_SEC
        self.wait = WebDriverWait(driver, self.timeout)
        self.last_alert_text = ""

    def open(self, path: str = "/") -> None:
        url = path if path.startswith("http") else f"{Config.BASE_URL}{path if path.startswith('/') else '/' + path}"
        self.driver.get(url)
        self.wait_for_ready()

    def wait_for_ready(self) -> None:
        try:
            self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")
        except UnexpectedAlertPresentException as exc:
            # Web chặn truy cập bằng window.alert (vd: "Bạn không có quyền truy cập trang này!")
            self.last_alert_text = exc.alert_text or ""
            self.accept_alert_if_present()
            self.wait.until(lambda d: d.execute_script("return document.readyState") == "complete")

    def wait_body_contains_any(self, texts: tuple, timeout: float = 6.0) -> str:
        """Chờ nội dung tải bất đồng bộ chứa một trong các chuỗi; trả về body (chữ thường)."""
        try:
            WebDriverWait(self.driver, timeout, poll_frequency=0.3).until(
                lambda d: any(t in d.find_element(By.TAG_NAME, "body").text.lower() for t in texts)
            )
        except TimeoutException:
            pass
        return self.get_body_text().lower()

    def accept_alert_after_action(self, timeout: float = 3.0) -> str:
        """Đóng alert (nếu có) xuất hiện sau một thao tác, trả về nội dung alert."""
        if self.has_alert(timeout):
            self.last_alert_text = self.accept_alert_if_present() or ""
        return self.last_alert_text

    def wait_for_result_count(self, timeout: float = 6.0) -> int:
        """Trang danh sách sách tải kết quả bất đồng bộ: ban đầu hiện "Tìm thấy 0" rồi mới cập nhật.

        Chờ tới khi số kết quả > 0 (hoặc hết thời gian) rồi trả về số đọc được, -1 nếu không có dòng đếm.
        """
        pattern = re.compile(r"Tìm thấy\s+(\d+)\s+cuốn sách")
        last = [-1]

        def _loaded(d):
            m = pattern.search(d.find_element(By.TAG_NAME, "body").text)
            last[0] = int(m.group(1)) if m else -1
            return last[0] > 0

        try:
            WebDriverWait(self.driver, timeout, poll_frequency=0.3).until(_loaded)
        except TimeoutException:
            pass
        return last[0]

    def find(self, locator: tuple, timeout: Optional[int] = None):
        w = WebDriverWait(self.driver, timeout) if timeout else self.wait
        return w.until(EC.visibility_of_element_located(locator))

    def find_present(self, locator: tuple, timeout: Optional[int] = None):
        w = WebDriverWait(self.driver, timeout) if timeout else self.wait
        return w.until(EC.presence_of_element_located(locator))

    def find_clickable(self, locator: tuple, timeout: Optional[int] = None):
        w = WebDriverWait(self.driver, timeout) if timeout else self.wait
        return w.until(EC.element_to_be_clickable(locator))

    def find_all(self, locator: tuple) -> list:
        return self.driver.find_elements(*locator)

    def click(self, locator: tuple, timeout: Optional[int] = None) -> None:
        el = self.find_clickable(locator, timeout)
        el.click()

    def js_click(self, locator: tuple) -> None:
        el = self.find_present(locator)
        self.driver.execute_script("arguments[0].click();", el)

    def type_text(self, locator: tuple, text: str, clear: bool = True) -> None:
        el = self.find(locator)
        if clear:
            el.clear()
        el.send_keys(text)

    def hover(self, locator: tuple) -> None:
        el = self.find(locator)
        ActionChains(self.driver).move_to_element(el).perform()

    def get_text(self, locator: tuple, default: str = "") -> str:
        try:
            return self.find(locator, timeout=3).text.strip()
        except TimeoutException:
            return default

    def is_visible(self, locator: tuple, timeout: int = 3) -> bool:
        try:
            self.find(locator, timeout=timeout)
            return True
        except TimeoutException:
            return False

    def scroll_to_bottom(self) -> None:
        self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

    def scroll_to_top(self) -> None:
        self.driver.execute_script("window.scrollTo(0, 0);")

    def wait_url_contains(self, fragment: str, timeout: Optional[int] = None) -> None:
        w = WebDriverWait(self.driver, timeout) if timeout else self.wait
        w.until(EC.url_contains(fragment))

    def get_title(self) -> str:
        return self.driver.title

    def get_body_text(self) -> str:
        return self.find_present((By.TAG_NAME, "body")).text

    def get_dom_content_loaded_ms(self) -> float:
        self.wait.until(
            lambda d: d.execute_script(
                "const t = window.performance.timing;"
                "return t && t.domContentLoadedEventEnd > 0 && t.navigationStart > 0;"
            )
        )
        return float(
            self.driver.execute_script(
                "const t = window.performance.timing;"
                "return t.domContentLoadedEventEnd - t.navigationStart;"
            )
        )

    def has_horizontal_overflow(self) -> bool:
        return bool(
            self.driver.execute_script(
                "return document.documentElement.scrollWidth > window.innerWidth + 1;"
            )
        )

    def get_broken_images(self) -> list[str]:
        return self.driver.execute_script(
            """
            return Array.from(document.querySelectorAll('img'))
              .filter(img => {
                const src = img.getAttribute('src') || '';
                return src.trim() !== '' && img.complete && img.naturalWidth === 0;
              })
              .map(img => img.getAttribute('src'));
            """
        )

    def get_severe_js_errors(self, ignore_substrings: tuple = ("favicon",)) -> list[str]:
        try:
            logs = self.driver.get_log("browser")
        except Exception:
            return []
        errors = []
        for entry in logs:
            if entry.get("level") == "SEVERE":
                msg = entry.get("message", "")
                if not any(sub in msg.lower() for sub in ignore_substrings):
                    errors.append(msg)
        return errors

    def set_local_storage(self, key: str, value: str) -> None:
        self.driver.execute_script("window.localStorage.setItem(arguments[0], arguments[1]);", key, value)

    def get_local_storage(self, key: str) -> Optional[str]:
        return self.driver.execute_script("return window.localStorage.getItem(arguments[0]);", key)

    def clear_local_storage(self) -> None:
        self.driver.execute_script("window.localStorage.clear();")

    def block_urls(self, patterns: list[str]) -> None:
        self.driver.execute_cdp_cmd("Network.enable", {})
        self.driver.execute_cdp_cmd("Network.setBlockedURLs", {"urls": patterns})

    def clear_blocked_urls(self) -> None:
        self.driver.execute_cdp_cmd("Network.setBlockedURLs", {"urls": []})

    def has_alert(self, timeout: float = 1.0) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(EC.alert_is_present())
            return True
        except TimeoutException:
            return False

    def accept_alert_if_present(self) -> Optional[str]:
        try:
            alert = self.driver.switch_to.alert
            txt = alert.text
            alert.accept()
            return txt
        except NoAlertPresentException:
            return None

    def get_toast_or_alert_text(self, timeout: int = 4) -> str:
        alert_txt = self.accept_alert_if_present()
        if alert_txt:
            return alert_txt
        try:
            els = WebDriverWait(self.driver, timeout).until(
                EC.presence_of_all_elements_located(AuthLocators.TOAST_OR_ERROR)
            )
            return " | ".join(e.text.strip() for e in els if e.text.strip())
        except TimeoutException:
            return ""