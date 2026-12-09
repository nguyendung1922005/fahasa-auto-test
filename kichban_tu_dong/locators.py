"""Toàn bộ cách xác định phần tử (locator) đặt ở một chỗ.
Khi giao diện Sahafa đổi, chỉ cần sửa file này."""
from selenium.webdriver.common.by import By


class Header:
    LOGO = (By.CSS_SELECTOR, "header a[href='/']")
    SEARCH_INPUT = (By.CSS_SELECTOR, "header input[placeholder^='Tìm kiếm sách']")
    SEARCH_BUTTON = (By.XPATH, "//header//input[starts-with(@placeholder,'Tìm kiếm sách')]/following-sibling::button")
    CART_LINK = (By.CSS_SELECTOR, "header a[href='/cart']")
    # Icon tài khoản: khối .group chứa nút "Đăng nhập" (chỉ hiện khi rê chuột vào)
    # Lưu ý: so khớp đúng class "group" (contains(@class,'group') sẽ khớp nhầm "group-hover:block")
    ACCOUNT_MENU = (By.XPATH, "(//header//div[contains(concat(' ',normalize-space(@class),' '),' group ')]"
                              "[.//button[normalize-space()='Đăng nhập']])[last()]")
    LOGIN_BUTTON = (By.XPATH, "//header//button[normalize-space()='Đăng nhập']")
    REGISTER_BUTTON = (By.XPATH, "//header//button[normalize-space()='Đăng ký']")
    SUGGESTION_HOBBIT = (By.XPATH, "//header//*[normalize-space()='The Hobbit']")


class AuthModal:
    # Hai nút tab trong popup (không phải nút submit, không nằm trong header)
    LOGIN_TAB = (By.XPATH, "//button[not(@type='submit')][normalize-space()='Đăng nhập'][not(ancestor::header)]")
    REGISTER_TAB = (By.XPATH, "//button[not(@type='submit')][normalize-space()='Đăng ký'][not(ancestor::header)]")
    EMAIL = (By.CSS_SELECTOR, "input[placeholder='Nhập địa chỉ email']")
    PASSWORD = (By.CSS_SELECTOR, "input[placeholder='Nhập mật khẩu']")
    SHOW_PASSWORD = (By.XPATH, "(//input[@placeholder='Nhập mật khẩu']/following::*[normalize-space()='Hiện'][not(*)])[1]")
    FORGOT_PASSWORD = (By.XPATH, "//*[normalize-space()='Quên mật khẩu?']")
    LOGIN_SUBMIT = (By.XPATH, "//button[@type='submit'][contains(.,'Đăng nhập')]")
    FULL_NAME = (By.CSS_SELECTOR, "input[placeholder='Ví dụ: Nguyễn Văn A']")
    REG_PASSWORD = (By.CSS_SELECTOR, "input[placeholder='Tối thiểu 8 ký tự...']")
    REGISTER_SUBMIT = (By.XPATH, "//button[@type='submit'][contains(.,'Đăng ký')]")
    TERMS_LINK = (By.XPATH, "//a[normalize-space()='Điều khoản sử dụng'][not(ancestor::footer)]")
    PRIVACY_LINK = (By.XPATH, "//a[normalize-space()='Chính sách bảo mật'][not(ancestor::footer)]")


class Home:
    TOP_SELLER_HEADING = (By.XPATH, "//main//*[normalize-space()='Top Bán Chạy Nhất' or normalize-space()='TOP BÁN CHẠY NHẤT']")
    # Thẻ sách theo tên (thẻ <a> có pointer-events-none nên phải bấm vào div cha)
    @staticmethod
    def book_card(title):
        return (By.XPATH, f"(//main//a[starts-with(@href,'/books/')][.//*[normalize-space()=\"{title}\"]])[1]")
    FLASH_SALE_CLOCK = (By.XPATH, "//*[normalize-space()='Kết thúc trong']/..")
    CATEGORY_FANTASY = (By.CSS_SELECTOR, "a[href='/books?category=fantasy']")


class SearchResult:
    COUNT_TEXT = (By.XPATH, "//main//*[starts-with(normalize-space(),'Tìm thấy')]")
    NOT_FOUND = (By.XPATH, "//*[normalize-space()='Không tìm thấy sách hoặc tác giả nào phù hợp.']")
    BACK_HOME = (By.XPATH, "//*[normalize-space()='Về trang chủ']")
    AUTHOR_LINES = (By.XPATH, "//main//*[starts-with(normalize-space(),'TG:')]")


class BookDetail:
    TITLE = (By.CSS_SELECTOR, "main h1")
    PRICE = (By.XPATH, "//main//span[contains(normalize-space(),' đ')][1]")
    STOCK_STATUS = (By.XPATH, "//main//*[normalize-space()='Còn hàng' or normalize-space()='Hết hàng']")
    SOLD = (By.XPATH, "//main//*[starts-with(normalize-space(),'Đã bán ')]")
    QTY = (By.CSS_SELECTOR, "main input[type='number']")
    MINUS = (By.XPATH, "//main//button[normalize-space()='-']")
    PLUS = (By.XPATH, "//main//button[normalize-space()='+']")
    ADD_TO_CART = (By.XPATH, "//button[normalize-space()='Thêm vào giỏ']")
    BUY_NOW = (By.XPATH, "//button[normalize-space()='Mua Ngay']")
    BREADCRUMB_HOME = (By.XPATH, "//main//a[normalize-space()='Trang chủ']")
    NOT_FOUND = (By.XPATH, "//*[normalize-space()='Không tìm thấy sách này.']")
    BACK_HOME = (By.XPATH, "//*[normalize-space()='Quay lại trang chủ']")


class Cart:
    HEADING = (By.XPATH, "//h1[contains(.,'Giỏ Hàng') or contains(.,'GIỎ HÀNG')]")
    EMPTY = (By.XPATH, "//*[normalize-space()='Giỏ hàng của bạn đang trống.']")
    SHOP_NOW = (By.XPATH, "//main//a[normalize-space()='Mua Sắm Ngay']")  # chữ in hoa là do CSS
    # Trong DOM viết thường "Địa chỉ giao hàng", chữ HOA trên màn hình là do CSS uppercase
    CHECKOUT_FORM = (By.XPATH, "//main//h2[normalize-space()='Địa chỉ giao hàng']")


class Page404:
    CODE = (By.XPATH, "//*[normalize-space()='404']")
    TITLE = (By.XPATH, "//*[normalize-space()='Trang không tìm thấy']")
    BACK_HOME = (By.XPATH, "//*[normalize-space()='Về trang chủ']")
