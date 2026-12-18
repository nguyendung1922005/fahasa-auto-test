from selenium.webdriver.common.by import By


class HomeLocators:
    HEADER = (By.TAG_NAME, "header")
    LOGO = (
        By.CSS_SELECTOR,
        "header a[href='/'], header .logo, header img[alt*='Sahafa' i], header img[alt*='logo' i]",
    )
    SEARCH_INPUT = (
        By.CSS_SELECTOR,
        "header input[type='search'], header input[placeholder*='Tìm kiếm' i], input[placeholder*='Tìm kiếm sách' i]",
    )
    SEARCH_BUTTON = (
        By.CSS_SELECTOR,
        "header button[type='submit'], header .search-btn, header button[aria-label*='tìm' i]",
    )
    AUTOCOMPLETE_ITEMS = (
        By.CSS_SELECTOR,
        ".search-suggestions a, .search-results-dropdown a, .autocomplete-list li, .search-dropdown a",
    )
    CART_ICON = (By.CSS_SELECTOR, "header a[href='/cart'], header .cart-icon, a[href*='/cart']")
    ACCOUNT_ICON = (
        By.CSS_SELECTOR,
        "header .account-menu, header .user-menu, header .account-icon, header [class*='account'], header [class*='user']",
    )
    LOGIN_MENU_BTN = (
        By.XPATH,
        "//button[contains(., 'Đăng nhập')] | //a[contains(., 'Đăng nhập')]",
    )
    REGISTER_MENU_BTN = (
        By.XPATH,
        "//button[contains(., 'Đăng ký')] | //a[contains(., 'Đăng ký')]",
    )
    LOGOUT_MENU_BTN = (
        By.XPATH,
        "//button[contains(., 'Đăng xuất')] | //a[contains(., 'Đăng xuất')]",
    )
    BOOK_CARDS = (By.CSS_SELECTOR, ".book-card, .product-card, a[href^='/books/']")
    FLASH_SALE_SECTION = (
        By.XPATH,
        "//*[contains(., 'Flash Sale') or contains(., 'FLASH SALE')]/ancestor::section[1] | //*[contains(@class,'flash-sale')]",
    )
    FLASH_SALE_CARDS = (By.CSS_SELECTOR, ".flash-sale-card, [class*='flash-sale'] .book-card, [class*='flash'] a[href^='/books/']")
    COUNTDOWN_TIMER = (By.CSS_SELECTOR, ".countdown, .timer, [class*='countdown'], [class*='timer']")
    FANTASY_CATEGORY_LINK = (
        By.XPATH,
        "//a[contains(., 'Giả Tưởng') or contains(@href, 'category=fantasy')]",
    )
    CHATBOT_TOGGLE = (
        By.CSS_SELECTOR,
        ".chatbot-toggle, .chat-toggle, button[aria-label*='chat' i], [class*='chat-btn'], [class*='chatbot'] button",
    )
    CHATBOT_INPUT = (
        By.CSS_SELECTOR,
        ".chatbot-input, .chat-input, [class*='chat'] input[type='text'], [class*='chat'] textarea",
    )
    CHATBOT_SEND = (
        By.CSS_SELECTOR,
        ".chatbot-send, .chat-send, [class*='chat'] button[type='submit']",
    )
    CHATBOT_MESSAGES = (
        By.CSS_SELECTOR,
        ".chatbot-messages, .chat-messages, [class*='chat-body'], [class*='message-list']",
    )
    GO_HOME_LINK = (
        By.XPATH,
        "//a[contains(., 'Về trang chủ') or contains(., 'Quay lại trang chủ')] | //button[contains(., 'Về trang chủ') or contains(., 'Quay lại trang chủ')]",
    )


class AuthLocators:
    MODAL = (By.CSS_SELECTOR, ".modal, [role='dialog'], .auth-modal")
    REGISTER_TAB = (By.XPATH, "//*[self::button or self::a or self::div][normalize-space()='Đăng ký']")
    LOGIN_TAB = (By.XPATH, "//*[self::button or self::a or self::div][normalize-space()='Đăng nhập']")
    FULL_NAME_INPUT = (
        By.CSS_SELECTOR,
        "input[name='full_name'], input[name='fullName'], input[placeholder*='Họ tên' i], input[placeholder*='họ và tên' i]",
    )
    EMAIL_INPUT = (By.CSS_SELECTOR, "input[type='email'], input[name='email'], input[placeholder*='email' i]")
    PASSWORD_INPUT = (By.CSS_SELECTOR, "input[name='password'], input[type='password'], input[placeholder*='mật khẩu' i]")
    SHOW_PWD_BTN = (
        By.XPATH,
        "//button[contains(., 'Hiện') or contains(., 'Ẩn')] | //span[normalize-space()='Hiện' or normalize-space()='Ẩn']",
    )
    SUBMIT_BTN = (By.CSS_SELECTOR, ".modal button[type='submit'], [role='dialog'] button[type='submit'], form button[type='submit']")
    FORGOT_LINK = (By.XPATH, "//a[contains(., 'Quên mật khẩu')] | //button[contains(., 'Quên mật khẩu')] | //span[contains(., 'Quên mật khẩu')]")
    TERMS_LINK = (By.XPATH, "//a[contains(., 'Điều khoản sử dụng')]")
    PRIVACY_LINK = (By.XPATH, "//a[contains(., 'Chính sách bảo mật')]")
    TOAST_OR_ERROR = (
        By.CSS_SELECTOR,
        ".toast, .alert, .error, .error-message, [role='alert'], .notification, [class*='toast'], [class*='swal']",
    )


class CatalogLocators:
    BOOK_CARDS = (By.CSS_SELECTOR, ".book-card, .product-card, [class*='book-item']")
    BOOK_TITLE = (By.TAG_NAME, "h1")
    BOOK_PRICE = (By.CSS_SELECTOR, ".price, .current-price, [class*='price']")
    ADD_TO_CART_BTN = (By.XPATH, "//button[contains(., 'Thêm vào giỏ')]")
    BUY_NOW_BTN = (By.XPATH, "//button[contains(., 'Mua Ngay') or contains(., 'Mua ngay')]")
    QTY_INPUT = (By.CSS_SELECTOR, ".quantity input, input[type='number'], input[readonly]")
    QTY_PLUS_BTN = (
        By.XPATH,
        "//button[normalize-space()='+'] | //div[contains(@class,'quantity')]//button[last()]",
    )
    QTY_MINUS_BTN = (
        By.XPATH,
        "//button[normalize-space()='-' or normalize-space()='−'] | //div[contains(@class,'quantity')]//button[1]",
    )
    BREADCRUMB = (By.CSS_SELECTOR, ".breadcrumb, nav[aria-label*='breadcrumb' i]")
    BREADCRUMB_HOME = (By.XPATH, "//*[contains(@class,'breadcrumb') or self::nav]//a[contains(., 'Trang chủ')]")
    GO_HOME_BTN = HomeLocators.GO_HOME_LINK


class CartLocators:
    ITEM_ROWS = (By.CSS_SELECTOR, ".cart-item, tbody tr, [class*='cart-item']")
    SHOP_NOW_BTN = (By.XPATH, "//a[contains(., 'MUA SẮM NGAY')] | //button[contains(., 'MUA SẮM NGAY')]")
    PROCEED_CHECKOUT_BTN = (
        By.XPATH,
        "//button[contains(., 'Tiến Hành Thanh Toán') or contains(., 'Thanh toán')] | //a[contains(., 'Tiến Hành Thanh Toán')]",
    )


class CheckoutLocators:
    FULL_NAME_INPUT = (By.CSS_SELECTOR, "input[name='fullName'], input[name='full_name'], input[placeholder*='Họ tên' i]")
    PHONE_INPUT = (By.CSS_SELECTOR, "input[name='phone'], input[type='tel'], input[placeholder*='điện thoại' i]")
    DETAIL_INPUT = (By.CSS_SELECTOR, "input[name='address'], textarea[name='address'], input[placeholder*='địa chỉ' i]")
    VOUCHER_INPUT = (By.CSS_SELECTOR, "input[placeholder*='mã giảm' i], input[placeholder*='voucher' i], input[name='voucher']")
    APPLY_VOUCHER_BTN = (By.XPATH, "//button[contains(., 'Áp dụng')]")
    PLACE_ORDER_BTN = (By.XPATH, "//button[contains(., 'Đặt hàng') or contains(., 'ĐẶT HÀNG')]")
    REQUIRED_MARKS = (By.XPATH, "//label[contains(., '*')] | //*[contains(@class,'required') and contains(., '*')]")


class ProfileLocators:
    TAB_GENERIC = "//button[contains(., '{tab}')] | //a[contains(., '{tab}')] | //li[contains(., '{tab}')]"


class BlogLocators:
    POST_CARDS = (By.CSS_SELECTOR, ".post-card, article, .blog-card, a[href^='/blog/']")
    POST_TITLE = (By.CSS_SELECTOR, "h2, h3, .post-title")


class AdminLocators:
    SIDEBAR = (By.CSS_SELECTOR, "aside, .sidebar, nav[class*='admin'], [class*='sidebar']")