from pages.base_page import BasePage
from locators import Home


class HomePage(BasePage):
    SECTIONS = ["Top Bán Chạy Nhất", "Danh Mục Sách", "Xu Hướng Mua Sắm", "Sách Mới Tuyển Chọn", "Gợi Ý Cho Bạn", "Kết thúc trong"]

    def has_section(self, title):
        # So sánh không phân biệt hoa thường (tiêu đề trên trang được viết HOA bằng CSS)
        return title.upper() in self.page_text().upper()

    def top_seller_text(self):
        heading = self.find(Home.TOP_SELLER_HEADING)
        return heading.find_element("xpath", "./ancestor::*[.//img][1]").text

    def flash_sale_clock(self):
        return self.text_of(Home.FLASH_SALE_CLOCK)

    def open_book_card(self, title):
        """Bấm vào thẻ sách có tên `title` trên trang chủ."""
        link = self.find(Home.book_card(title))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'})", link)
        link.find_element("xpath", "..").click()  # thẻ <a> có pointer-events-none nên bấm vào div cha

    def broken_images(self):
        # Cuộn hết trang để ảnh tải lười (lazy) được tải, rồi liệt kê ảnh lỗi
        self.driver.set_script_timeout(40)
        self.driver.execute_async_script("""
            const done = arguments[arguments.length - 1];
            let y = 0;
            const t = setInterval(() => { window.scrollTo(0, y += 600);
              if (y > document.body.scrollHeight) { clearInterval(t); waitImages(Date.now()); } }, 100);
            // Chờ mọi ảnh tải xong (tối đa 20 giây) rồi mới kết luận ảnh nào lỗi
            function waitImages(t0) {
              const pending = [...document.images].filter(i => i.src && !i.complete).length;
              if (pending === 0 || Date.now() - t0 > 20000) done(); else setTimeout(() => waitImages(t0), 300);
            }
        """)
        return self.driver.execute_script(
            "return [...document.images].filter(i => i.complete && i.naturalWidth === 0 && i.src).map(i => i.src)")

    def dom_content_loaded_ms(self):
        return self.driver.execute_script(
            "const n = performance.getEntriesByType('navigation')[0]; return n.domContentLoadedEventEnd - n.startTime;")
