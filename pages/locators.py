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
    # Nút kính lúp nằm ngay sau ô tìm kiếm
    SEARCH_BUTTON = (By.CSS_SELECTOR, "header input[placeholder*='Tìm kiếm' i] + button")
    # Mỗi gợi ý là 1 khối trong danh sách cuộn bên dưới ô tìm kiếm
    AUTOCOMPLETE_ITEMS = (By.CSS_SELECTOR, "header .custom-scrollbar > div")
    CART_ICON = (By.CSS_SELECTOR, "header a[href='/cart'], header .cart-icon, a[href*='/cart']")
    # Icon tài khoản: khối "group" ngay sau icon giỏ hàng trên header (Vue + Tailwind, không có class riêng)
    ACCOUNT_ICON = (
        By.XPATH,
        "//header//a[@href='/cart']/following-sibling::div[contains(@class,'group')][1]",
    )
    _ACCOUNT_MENU = "//header//a[@href='/cart']/following-sibling::div[contains(@class,'group')][1]"
    LOGIN_MENU_BTN = (By.XPATH, _ACCOUNT_MENU + "//*[self::button or self::a][contains(., 'Đăng nhập')]")
    REGISTER_MENU_BTN = (By.XPATH, _ACCOUNT_MENU + "//*[self::button or self::a][contains(., 'Đăng ký')]")
    LOGOUT_MENU_BTN = (
        By.XPATH,
        _ACCOUNT_MENU + "//*[self::button or self::a or self::li or self::div][normalize-space()='Đăng xuất']",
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
    # Chatbot: nút tròn cố định góc phải dưới; khung chat mở phía trên nút
    _CHAT_INPUT_XP = "//input[contains(@placeholder, 'Nhập tin nhắn')]"
    CHATBOT_TOGGLE = (
        By.XPATH,
        "//div[contains(@class,'fixed') and contains(@class,'bottom-') and contains(@class,'right-')]/button",
    )
    CHATBOT_INPUT = (By.XPATH, _CHAT_INPUT_XP)
    CHATBOT_SEND = (By.XPATH, _CHAT_INPUT_XP + "/following-sibling::button")
    CHATBOT_MESSAGES = (By.XPATH, _CHAT_INPUT_XP + "/../preceding-sibling::div[1]")
    GO_HOME_LINK = (
        By.XPATH,
        "//a[contains(., 'Về trang chủ') or contains(., 'Quay lại trang chủ')] | //button[contains(., 'Về trang chủ') or contains(., 'Quay lại trang chủ')]",
    )


class AuthLocators:
    # Popup đăng nhập/đăng ký: lớp phủ toàn màn hình "fixed inset-0"
    _MODAL_XP = "//div[contains(@class,'fixed') and contains(@class,'inset-0')][.//form]"
    MODAL = (By.XPATH, _MODAL_XP)
    REGISTER_TAB = (By.XPATH, _MODAL_XP + "//button[not(@type='submit')][normalize-space()='Đăng ký']")
    LOGIN_TAB = (By.XPATH, _MODAL_XP + "//button[not(@type='submit')][normalize-space()='Đăng nhập']")
    FULL_NAME_INPUT = (
        By.CSS_SELECTOR,
        "input[name='full_name'], input[name='fullName'], input[placeholder*='Họ tên' i], "
        "input[placeholder*='họ và tên' i], div.inset-0 form input[type='text']",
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
    # Trang chi tiết có thêm <h1> "Gợi Ý Cho Bạn" của khối gợi ý -> loại ra
    BOOK_TITLE = (By.XPATH, "//main//h1[not(contains(., 'Gợi Ý')) and not(contains(., 'GỢI Ý'))]")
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
    # Breadcrumb "Trang chủ / Tên sách" là dòng đầu tiên trong <main>
    BREADCRUMB_HOME = (By.XPATH, "(//main//a[@href='/' and normalize-space()='Trang chủ'])[1]")
    BREADCRUMB = (By.XPATH, "(//main//a[@href='/' and normalize-space()='Trang chủ'])[1]/..")
    GO_HOME_BTN = HomeLocators.GO_HOME_LINK


class CartLocators:
    ITEM_ROWS = (By.CSS_SELECTOR, ".cart-item, tbody tr, [class*='cart-item']")
    SHOP_NOW_BTN = (
        By.XPATH,
        "//*[self::a or self::button][contains(., 'Mua Sắm Ngay') or contains(., 'MUA SẮM NGAY') or contains(., 'Mua sắm ngay')]",
    )
    PROCEED_CHECKOUT_BTN = (
        By.XPATH,
        "//button[contains(., 'Tiến Hành Thanh Toán') or contains(., 'Thanh toán')] | //a[contains(., 'Tiến Hành Thanh Toán')]",
    )


class CheckoutLocators:
    # Ô nhập không có name/placeholder: tìm theo nhãn đứng ngay trước
    ADDRESS_SELECT = (By.XPATH, "//h2[contains(., 'Địa chỉ giao hàng') or contains(., 'ĐỊA CHỈ GIAO HÀNG')]/following::select[1]")
    FULL_NAME_INPUT = (By.XPATH, "//label[contains(., 'Họ và tên')]/following-sibling::input[1]")
    PHONE_INPUT = (By.XPATH, "//label[contains(., 'Số điện thoại')]/following-sibling::input[1]")
    DETAIL_INPUT = (By.XPATH, "//label[contains(., 'Địa chỉ chi tiết')]/following-sibling::input[1]")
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