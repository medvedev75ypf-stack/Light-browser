import sys
import os
import json
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLineEdit, QVBoxLayout, 
                             QWidget, QHBoxLayout, QPushButton, QLabel, QMenu,
                             QAction, QFileDialog, QDialog, QFormLayout, QDialogButtonBox,
                             QRadioButton, QGroupBox, QProgressBar, QMessageBox,
                             QTabWidget, QShortcut, QComboBox)
from PyQt5.QtCore import QUrl, Qt, QTimer, QSettings
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineProfile, QWebEnginePage, QWebEngineSettings
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QBrush, QKeySequence
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
import urllib.parse

# OAuth 2.0 настройки (можно заменить на свои)
OAUTH_CONFIG = {
    "client_id": "YOUR_CLIENT_ID",
    "client_secret": "YOUR_CLIENT_SECRET",
    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
    "token_uri": "https://oauth2.googleapis.com/token",
    "redirect_uri": "http://localhost:8080/callback",
    "scope": "openid email profile"
}

# Мультиязычность
TRANSLATIONS = {
    "ru": {
        "window_title": "Light Браузер",
        "new_tab": "Новая вкладка",
        "back": "←",
        "forward": "→",
        "reload": "↻",
        "stop": "✕",
        "downloads": "📥",
        "settings": "⚙️",
        "url_placeholder": "Введите URL или поисковый запрос...",
        "settings_menu": "Настройки",
        "theme": "Тема",
        "light_theme": "Светлая",
        "dark_theme": "Тёмная",
        "language": "Язык",
        "russian": "Русский",
        "english": "Английский",
        "homepage": "Начальная страница...",
        "download_folder": "Папка загрузок...",
        "clear_data": "Очистить данные",
        "data_cleared": "Данные очищены!",
        "download_started": "Загрузка началась",
        "welcome": "Добро пожаловать в Light",
        "enter_name": "Введите ваше имя:",
        "name_placeholder": "Ваше имя...",
        "ok": "ОК",
        "cancel": "Отмена",
        "homepage_settings": "Настройка начальной страницы",
        "choose_homepage": "Выберите начальную страницу:",
        "light_search": "Light Поиск (рекомендуется)",
        "google": "Google",
        "custom_url": "Свой URL",
        "light_search_desc": "Подходит для слабых ПК",
        "light_search_subtitle": "Быстрый и удобный поиск • Подходит для слабых ПК",
        "search_placeholder": "Введите поисковый запрос...",
        "add_tile": "Добавить",
        "tile_title_prompt": "Название сайта:",
        "tile_url_prompt": "URL сайта (например, vk.com):",
        "tile_added": "Плитка '{title}' добавлена!",
        "downloads_tooltip": "Загрузки: {path}",
        "loading": "Загрузка...",
        "error": "Ошибка",
        "browser_error": "Не удалось запустить браузер:",
        "oauth_login": "Войти через Google",
        "logout": "Выйти",
        "logged_in_as": "Вы вошли как: {name}",
        "not_logged_in": "Не авторизован",
        "save_settings": "Сохранить настройки",
        "settings_saved": "Настройки сохранены",
    },
    "en": {
        "window_title": "Light Browser",
        "new_tab": "New Tab",
        "back": "←",
        "forward": "→",
        "reload": "↻",
        "stop": "✕",
        "downloads": "📥",
        "settings": "⚙️",
        "url_placeholder": "Enter URL or search query...",
        "settings_menu": "Settings",
        "theme": "Theme",
        "light_theme": "Light",
        "dark_theme": "Dark",
        "language": "Language",
        "russian": "Russian",
        "english": "English",
        "homepage": "Homepage...",
        "download_folder": "Download folder...",
        "clear_data": "Clear data",
        "data_cleared": "Data cleared!",
        "download_started": "Download started",
        "welcome": "Welcome to Light",
        "enter_name": "Enter your name:",
        "name_placeholder": "Your name...",
        "ok": "OK",
        "cancel": "Cancel",
        "homepage_settings": "Homepage Settings",
        "choose_homepage": "Choose homepage:",
        "light_search": "Light Search (recommended)",
        "google": "Google",
        "custom_url": "Custom URL",
        "light_search_desc": "Suitable for low-end PCs",
        "light_search_subtitle": "Fast and convenient search • Suitable for low-end PCs",
        "search_placeholder": "Enter search query...",
        "add_tile": "Add",
        "tile_title_prompt": "Site name:",
        "tile_url_prompt": "URL (e.g., vk.com):",
        "tile_added": "Tile '{title}' added!",
        "downloads_tooltip": "Downloads: {path}",
        "loading": "Loading...",
        "error": "Error",
        "browser_error": "Failed to start browser:",
        "oauth_login": "Sign in with Google",
        "logout": "Sign out",
        "logged_in_as": "Logged in as: {name}",
        "not_logged_in": "Not logged in",
        "save_settings": "Save Settings",
        "settings_saved": "Settings saved",
    }
}

class OAuthDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("OAuth 2.0 Login")
        self.setFixedSize(500, 600)
        
        layout = QVBoxLayout(self)
        
        self.webview = QWebEngineView()
        layout.addWidget(self.webview)
        
        # Формируем URL для авторизации
        params = {
            "client_id": OAUTH_CONFIG["client_id"],
            "redirect_uri": OAUTH_CONFIG["redirect_uri"],
            "response_type": "code",
            "scope": OAUTH_CONFIG["scope"],
            "access_type": "offline",
            "prompt": "consent"
        }
        auth_url = OAUTH_CONFIG["auth_uri"] + "?" + urllib.parse.urlencode(params)
        self.webview.setUrl(QUrl(auth_url))
        
        self.webview.urlChanged.connect(self.on_url_changed)
        self.auth_code = None
    
    def on_url_changed(self, url):
        if url.toString().startswith(OAUTH_CONFIG["redirect_uri"]):
            parsed = urllib.parse.urlparse(url.toString())
            params = urllib.parse.parse_qs(parsed.query)
            if "code" in params:
                self.auth_code = params["code"][0]
                self.accept()

class FirstRunDialog(QDialog):
    def __init__(self, translations, parent=None):
        super().__init__(parent)
        self.tr = translations
        self.setWindowTitle(self.tr["welcome"])
        self.setFixedSize(400, 200)
        
        layout = QFormLayout(self)
        label = QLabel(self.tr["enter_name"])
        layout.addRow(label)
        
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(self.tr["name_placeholder"])
        layout.addRow(self.name_input)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
    
    def get_name(self):
        return self.name_input.text().strip()

class HomePageDialog(QDialog):
    def __init__(self, current_url, translations, parent=None):
        super().__init__(parent)
        self.tr = translations
        self.setWindowTitle(self.tr["homepage_settings"])
        self.setFixedSize(400, 250)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(10)
        
        label = QLabel(self.tr["choose_homepage"])
        label.setStyleSheet("font-size: 14px; font-weight: bold;")
        layout.addWidget(label)
        
        self.light_search_radio = QRadioButton(self.tr["light_search"])
        self.google_radio = QRadioButton(self.tr["google"])
        self.custom_radio = QRadioButton(self.tr["custom_url"])
        
        layout.addWidget(self.light_search_radio)
        
        light_desc = QLabel(f"  {self.tr['light_search_desc']}")
        light_desc.setStyleSheet("color: #666; font-size: 12px; margin-left: 20px;")
        layout.addWidget(light_desc)
        
        layout.addWidget(self.google_radio)
        layout.addWidget(self.custom_radio)
        
        self.custom_input = QLineEdit()
        self.custom_input.setPlaceholderText("https://example.com")
        self.custom_input.setEnabled(False)
        self.custom_radio.toggled.connect(lambda checked: self.custom_input.setEnabled(checked))
        layout.addWidget(self.custom_input)
        
        if "light-search" in current_url:
            self.light_search_radio.setChecked(True)
        elif "google.com" in current_url:
            self.google_radio.setChecked(True)
        else:
            self.custom_radio.setChecked(True)
            self.custom_input.setText(current_url)
        
        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_homepage(self):
        if self.light_search_radio.isChecked():
            return "light-search"
        elif self.google_radio.isChecked():
            return "https://www.google.com"
        else:
            url = self.custom_input.text().strip()
            if url and not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            return url if url else "https://www.google.com"

class BrowserTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_browser = parent
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.webview = QWebEngineView()
        
        profile = QWebEngineProfile.defaultProfile()
        profile.setHttpUserAgent(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        
        page = self.webview.page()
        settings = page.settings()
        settings.setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.JavascriptCanOpenWindows, True)
        settings.setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.PluginsEnabled, True)
        settings.setAttribute(QWebEngineSettings.FullScreenSupportEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebGLEnabled, True)
        
        self.webview.urlChanged.connect(self.on_url_changed)
        self.webview.titleChanged.connect(self.on_title_changed)
        self.webview.loadStarted.connect(self.on_load_started)
        self.webview.loadFinished.connect(self.on_load_finished)
        self.webview.createWindow = self.create_window
        
        layout.addWidget(self.webview)
        
        self.loading_overlay = LoadingOverlay(self.webview, parent.tr if parent else None)
        self.loading_overlay.setGeometry(self.webview.geometry())
    
    def create_window(self, window_type):
        if self.parent_browser:
            return self.parent_browser.create_new_tab()
        return None
    
    def on_url_changed(self, url):
        if self.parent_browser and self.parent_browser.tabs.currentWidget() == self:
            self.parent_browser.url_bar.setText(url.toString())
    
    def on_title_changed(self, title):
        if self.parent_browser:
            index = self.parent_browser.tabs.indexOf(self)
            if index >= 0:
                short_title = title[:25] + "..." if len(title) > 25 else title
                self.parent_browser.tabs.setTabText(index, short_title)
    
    def on_load_started(self):
        self.loading_overlay.setGeometry(self.webview.geometry())
        self.loading_overlay.show()
        if self.parent_browser:
            self.parent_browser.reload_button.setText(self.parent_browser.tr["stop"])
    
    def on_load_finished(self, ok):
        self.loading_overlay.hide()
        if self.parent_browser:
            self.parent_browser.reload_button.setText(self.parent_browser.tr["reload"])
            self.parent_browser.update_back_forward_buttons()
    
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.loading_overlay.setGeometry(self.webview.geometry())

class LoadingOverlay(QWidget):
    def __init__(self, parent=None, tr=None):
        super().__init__(parent)
        self.tr = tr or TRANSLATIONS["ru"]
        self.setAttribute(Qt.WA_TransparentForMouseEvents)
        self.hide()
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        
        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.setTextVisible(False)
        self.progress.setFixedSize(100, 4)
        self.progress.setStyleSheet("""
            QProgressBar {
                border: none;
                background: rgba(0, 0, 0, 0.3);
                border-radius: 2px;
            }
            QProgressBar::chunk {
                background: #4285f4;
                border-radius: 2px;
            }
        """)
        layout.addWidget(self.progress)
        
        self.label = QLabel(self.tr["loading"])
        self.label.setStyleSheet("""
            color: white;
            font-size: 12px;
            background: rgba(0, 0, 0, 0.5);
            padding: 5px 10px;
            border-radius: 10px;
        """)
        self.label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.label)

class RoundedIconLabel(QLabel):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser
        self.original_pixmap = None
        self.setFixedSize(40, 40)
        self.setScaledContents(False)
    
    def setPixmap(self, pixmap):
        self.original_pixmap = pixmap
        self.update_display()
    
    def update_display(self):
        if self.original_pixmap and not self.original_pixmap.isNull():
            pixmap = self.original_pixmap.copy()
            
            if hasattr(self.browser, 'current_theme') and self.browser.current_theme == "dark":
                image = pixmap.toImage()
                image.invertPixels()
                pixmap = QPixmap.fromImage(image)
            
            rounded = QPixmap(pixmap.size())
            rounded.fill(Qt.transparent)
            
            painter = QPainter(rounded)
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setBrush(QBrush(pixmap))
            painter.setPen(Qt.NoPen)
            painter.drawRoundedRect(pixmap.rect(), 15, 15)
            painter.end()
            
            super().setPixmap(rounded.scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))

class LightBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_theme = "light"
        self.language = "ru"
        self.oauth_token = None
        self.user_info = None
        
        self.setup_folders()
        self.load_all_settings()
        
        self.tr = TRANSLATIONS[self.language]
        
        self.setWindowTitle(self.tr["window_title"])
        self.resize(1200, 800)
        self.setMinimumSize(800, 600)
        
        self.user_name = self.load_user_name()
        if not self.user_name and not self.oauth_token:
            self.user_name = self.ask_user_name()
        
        profile = QWebEngineProfile.defaultProfile()
        profile.setHttpUserAgent(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        profile.setDownloadPath(self.download_path)
        profile.downloadRequested.connect(self.handle_download)
        profile.setPersistentStoragePath(os.path.join(self.user_folder, "storage"))
        profile.setPersistentCookiesPolicy(QWebEngineProfile.ForcePersistentCookies)
        
        self.setup_ui()
        self.load_icon()
        self.setup_shortcuts()
        
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - 1200) // 2
        y = (screen.height() - 800) // 2
        self.move(x, y)
        
        QTimer.singleShot(100, self.apply_saved_theme)
        QTimer.singleShot(500, self.play_startup_sound)
        
        self.fullscreen = False
    
    def setup_folders(self):
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        self.pb_folder = os.path.join(desktop, "PB")
        self.downloads_folder = os.path.join(self.pb_folder, "Downloads")
        self.user_folder = os.path.join(self.pb_folder, "User")
        self.icon_folder = os.path.join(self.pb_folder, "Icon")
        self.music_folder = os.path.join(self.pb_folder, "Music")
        
        for folder in [self.pb_folder, self.downloads_folder, self.user_folder, 
                      self.icon_folder, self.music_folder]:
            if not os.path.exists(folder):
                os.makedirs(folder)
    
    def load_all_settings(self):
        settings_file = os.path.join(self.user_folder, "settings.json")
        
        # Значения по умолчанию
        self.homepage = "light-search"
        self.download_path = self.downloads_folder
        self.theme = "light"
        self.language = "ru"
        self.tiles = [{"title": "ВКонтакте", "url": "https://vk.com"}]
        
        if os.path.exists(settings_file):
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.homepage = data.get("homepage", self.homepage)
                    self.download_path = data.get("download_path", self.download_path)
                    self.theme = data.get("theme", self.theme)
                    self.language = data.get("language", self.language)
                    self.tiles = data.get("tiles", self.tiles)
                    self.oauth_token = data.get("oauth_token")
                    self.user_info = data.get("user_info")
            except:
                pass
    
    def save_all_settings(self):
        settings_file = os.path.join(self.user_folder, "settings.json")
        try:
            data = {
                "homepage": self.homepage,
                "download_path": self.download_path,
                "theme": self.current_theme,
                "language": self.language,
                "tiles": self.tiles,
                "oauth_token": self.oauth_token,
                "user_info": self.user_info
            }
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def handle_download(self, download):
        download.accept()
        self.show_notification(self.tr["download_started"])
    
    def play_startup_sound(self):
        sound_path = os.path.join(self.music_folder, "start.mp3")
        if os.path.exists(sound_path):
            try:
                self.player = QMediaPlayer()
                self.player.setMedia(QMediaContent(QUrl.fromLocalFile(sound_path)))
                self.player.setVolume(50)
                self.player.play()
            except:
                pass
    
    def load_user_name(self):
        if self.user_info:
            return self.user_info.get("name", "")
        
        user_file = os.path.join(self.user_folder, "user_info.txt")
        if os.path.exists(user_file):
            try:
                with open(user_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return data.get("name", "")
            except:
                pass
        return ""
    
    def ask_user_name(self):
        dialog = FirstRunDialog(self.tr, self)
        if dialog.exec_() == QDialog.Accepted:
            name = dialog.get_name()
            if name:
                return name
        return self.tr["not_logged_in"].split()[0] if " " in self.tr["not_logged_in"] else "User"
    
    def load_icon(self):
        icon_path = os.path.join(self.icon_folder, "icon.png")
        if os.path.exists(icon_path):
            pixmap = QPixmap(icon_path)
            if not pixmap.isNull():
                self.icon_label.original_pixmap = pixmap
                self.icon_label.update_display()
                self.setWindowIcon(QIcon(icon_path))
    
    def setup_shortcuts(self):
        QShortcut(QKeySequence("Ctrl+T"), self, self.new_tab)
        QShortcut(QKeySequence("Ctrl+W"), self, self.close_current_tab)
        QShortcut(QKeySequence("Ctrl+R"), self, self.reload_page)
        QShortcut(QKeySequence("Ctrl+L"), self, self.focus_url_bar)
        QShortcut(QKeySequence("F5"), self, self.reload_page)
        QShortcut(QKeySequence("F11"), self, self.toggle_fullscreen)
        QShortcut(QKeySequence("Ctrl+Tab"), self, self.next_tab)
        QShortcut(QKeySequence("Ctrl+Shift+Tab"), self, self.prev_tab)
    
    def setup_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        self.top_panel = QWidget()
        self.top_panel.setFixedHeight(50)
        top_layout = QHBoxLayout(self.top_panel)
        top_layout.setContentsMargins(10, 5, 10, 5)
        top_layout.setSpacing(5)
        
        self.back_button = QPushButton(self.tr["back"])
        self.back_button.setFixedSize(35, 35)
        self.back_button.clicked.connect(self.go_back)
        self.back_button.setEnabled(False)
        top_layout.addWidget(self.back_button)
        
        self.forward_button = QPushButton(self.tr["forward"])
        self.forward_button.setFixedSize(35, 35)
        self.forward_button.clicked.connect(self.go_forward)
        self.forward_button.setEnabled(False)
        top_layout.addWidget(self.forward_button)
        
        self.reload_button = QPushButton(self.tr["reload"])
        self.reload_button.setFixedSize(35, 35)
        self.reload_button.clicked.connect(self.reload_page)
        top_layout.addWidget(self.reload_button)
        
        self.icon_label = RoundedIconLabel(self)
        top_layout.addWidget(self.icon_label)
        
        display_name = self.user_name if self.user_name else self.tr["not_logged_in"]
        self.user_label = QLabel(display_name)
        top_layout.addWidget(self.user_label)
        
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText(self.tr["url_placeholder"])
        self.url_bar.returnPressed.connect(self.load_url)
        top_layout.addWidget(self.url_bar)
        
        self.download_button = QPushButton(self.tr["downloads"])
        self.download_button.setFixedSize(35, 35)
        self.download_button.clicked.connect(self.open_downloads_folder)
        self.download_button.setToolTip(self.tr["downloads_tooltip"].format(path=self.download_path))
        top_layout.addWidget(self.download_button)
        
        self.settings_button = QPushButton(self.tr["settings"])
        self.settings_button.setFixedSize(35, 35)
        self.settings_button.clicked.connect(self.show_settings_menu)
        top_layout.addWidget(self.settings_button)
        
        main_layout.addWidget(self.top_panel)
        
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.on_tab_changed)
        self.tabs.setDocumentMode(True)
        self.tabs.setMovable(True)
        self.tabs.setUsesScrollButtons(True)
        self.tabs.setElideMode(Qt.ElideRight)
        
        self.new_tab_btn = QPushButton("+")
        self.new_tab_btn.setFixedSize(28, 28)
        self.new_tab_btn.clicked.connect(self.new_tab)
        self.new_tab_btn.setStyleSheet("""
            QPushButton {
                font-size: 18px;
                font-weight: bold;
                border-radius: 14px;
            }
        """)
        self.tabs.setCornerWidget(self.new_tab_btn, Qt.TopRightCorner)
        
        main_layout.addWidget(self.tabs)
        
        self.new_tab()
        
        self.settings_menu = self.create_settings_menu()
    
    def create_settings_menu(self):
        menu = QMenu(self.tr["settings_menu"], self)
        
        theme_menu = menu.addMenu(self.tr["theme"])
        light_action = QAction(self.tr["light_theme"], self)
        light_action.triggered.connect(lambda: self.set_theme("light"))
        dark_action = QAction(self.tr["dark_theme"], self)
        dark_action.triggered.connect(lambda: self.set_theme("dark"))
        theme_menu.addAction(light_action)
        theme_menu.addAction(dark_action)
        
        lang_menu = menu.addMenu(self.tr["language"])
        ru_action = QAction(self.tr["russian"], self)
        ru_action.triggered.connect(lambda: self.set_language("ru"))
        en_action = QAction(self.tr["english"], self)
        en_action.triggered.connect(lambda: self.set_language("en"))
        lang_menu.addAction(ru_action)
        lang_menu.addAction(en_action)
        
        menu.addSeparator()
        
        oauth_action = QAction(self.tr["oauth_login"], self)
        oauth_action.triggered.connect(self.start_oauth)
        menu.addAction(oauth_action)
        
        menu.addSeparator()
        
        homepage_action = QAction(self.tr["homepage"], self)
        homepage_action.triggered.connect(self.choose_homepage)
        menu.addAction(homepage_action)
        
        download_action = QAction(self.tr["download_folder"], self)
        download_action.triggered.connect(self.choose_download_folder)
        menu.addAction(download_action)
        
        menu.addSeparator()
        
        save_action = QAction(self.tr["save_settings"], self)
        save_action.triggered.connect(self.save_settings_manually)
        menu.addAction(save_action)
        
        clear_action = QAction(self.tr["clear_data"], self)
        clear_action.triggered.connect(self.clear_data)
        menu.addAction(clear_action)
        
        return menu
    
    def set_language(self, lang):
        self.language = lang
        self.tr = TRANSLATIONS[lang]
        self.update_ui_texts()
        self.save_all_settings()
    
    def update_ui_texts(self):
        self.setWindowTitle(self.tr["window_title"])
        self.back_button.setText(self.tr["back"])
        self.forward_button.setText(self.tr["forward"])
        self.reload_button.setText(self.tr["reload"])
        self.download_button.setText(self.tr["downloads"])
        self.settings_button.setText(self.tr["settings"])
        self.url_bar.setPlaceholderText(self.tr["url_placeholder"])
        self.download_button.setToolTip(self.tr["downloads_tooltip"].format(path=self.download_path))
        
        display_name = self.user_name if self.user_name else self.tr["not_logged_in"]
        if self.user_info:
            display_name = self.tr["logged_in_as"].format(name=self.user_info.get("name", self.user_name))
        self.user_label.setText(display_name)
        
        self.settings_menu = self.create_settings_menu()
    
    def start_oauth(self):
        dialog = OAuthDialog(self)
        if dialog.exec_() == QDialog.Accepted and dialog.auth_code:
            # В реальном приложении здесь нужно обменять код на токен
            self.oauth_token = "demo_token_" + dialog.auth_code[:10]
            self.user_info = {
                "name": "OAuth User",
                "email": "user@example.com"
            }
            self.user_name = self.user_info["name"]
            self.update_ui_texts()
            self.save_all_settings()
            self.show_notification("OAuth login successful!")
    
    def save_settings_manually(self):
        self.save_all_settings()
        self.show_notification(self.tr["settings_saved"])
    
    def closeEvent(self, event):
        self.save_all_settings()
        event.accept()
    
    def new_tab(self, url=None):
        tab = BrowserTab(self)
        index = self.tabs.addTab(tab, self.tr["new_tab"])
        self.tabs.setCurrentIndex(index)
        
        if url:
            tab.webview.setUrl(QUrl(url))
        else:
            if self.homepage == "light-search":
                tab.webview.setHtml(self.get_light_search_html())
            else:
                tab.webview.setUrl(QUrl(self.homepage))
        
        return tab.webview
    
    def create_new_tab(self):
        return self.new_tab()
    
    def close_current_tab(self):
        if self.tabs.count() > 1:
            self.close_tab(self.tabs.currentIndex())
    
    def close_tab(self, index):
        if self.tabs.count() > 1:
            widget = self.tabs.widget(index)
            widget.deleteLater()
            self.tabs.removeTab(index)
    
    def next_tab(self):
        current = self.tabs.currentIndex()
        if current < self.tabs.count() - 1:
            self.tabs.setCurrentIndex(current + 1)
        else:
            self.tabs.setCurrentIndex(0)
    
    def prev_tab(self):
        current = self.tabs.currentIndex()
        if current > 0:
            self.tabs.setCurrentIndex(current - 1)
        else:
            self.tabs.setCurrentIndex(self.tabs.count() - 1)
    
    def on_tab_changed(self, index):
        if index >= 0:
            tab = self.tabs.widget(index)
            if tab and tab.webview.url():
                self.url_bar.setText(tab.webview.url().toString())
            self.update_back_forward_buttons()
    
    def update_back_forward_buttons(self):
        tab = self.current_tab()
        if tab:
            self.back_button.setEnabled(tab.webview.history().canGoBack())
            self.forward_button.setEnabled(tab.webview.history().canGoForward())
    
    def current_tab(self):
        return self.tabs.currentWidget()
    
    def go_back(self):
        tab = self.current_tab()
        if tab:
            tab.webview.back()
    
    def go_forward(self):
        tab = self.current_tab()
        if tab:
            tab.webview.forward()
    
    def reload_page(self):
        tab = self.current_tab()
        if tab:
            tab.webview.reload()
    
    def focus_url_bar(self):
        self.url_bar.selectAll()
        self.url_bar.setFocus()
    
    def toggle_fullscreen(self):
        if self.fullscreen:
            self.showNormal()
            self.fullscreen = False
        else:
            self.showFullScreen()
            self.fullscreen = True
    
    def get_light_search_html(self):
        if self.current_theme == "dark":
            bg_color = "#1e1e1e"
            text_color = "#ffffff"
            subtext_color = "#aaaaaa"
            tile_bg = "#2d2d2d"
            input_bg = "#2d2d2d"
            input_border = "#555555"
        else:
            bg_color = "#ffffff"
            text_color = "#333333"
            subtext_color = "#666666"
            tile_bg = "#f5f5f5"
            input_bg = "#ffffff"
            input_border = "#dddddd"
        
        tiles_html = ""
        for tile in self.tiles:
            tiles_html += f"""
            <div class="tile" onclick="openInNewTab('{tile['url']}')">
                <div class="tile-icon">{tile['title'][0].upper()}</div>
                <div class="tile-title">{tile['title']}</div>
            </div>
            """
        
        tiles_html += f"""
        <div class="tile add-tile" onclick="addTile()">
            <div class="tile-icon">+</div>
            <div class="tile-title">{self.tr['add_tile']}</div>
        </div>
        """
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Light</title>
            <style>
                * {{ margin: 0; padding: 0; box-sizing: border-box; }}
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    background-color: {bg_color};
                    color: {text_color};
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    min-height: 100vh;
                    padding: 20px;
                }}
                .container {{
                    max-width: 800px;
                    width: 100%;
                    text-align: center;
                }}
                h1 {{
                    font-size: 48px;
                    margin-bottom: 10px;
                }}
                .highlight {{
                    color: #4285f4;
                }}
                .subtitle {{
                    margin-bottom: 40px;
                    color: {subtext_color};
                    font-size: 14px;
                }}
                .search-box {{
                    width: 100%;
                    padding: 15px 20px;
                    font-size: 16px;
                    border: 2px solid {input_border};
                    border-radius: 50px;
                    outline: none;
                    background: {input_bg};
                    color: {text_color};
                    margin-bottom: 40px;
                }}
                .search-box:focus {{ border-color: #4285f4; }}
                .tiles-grid {{
                    display: grid;
                    grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
                    gap: 20px;
                }}
                .tile {{
                    background: {tile_bg};
                    border-radius: 10px;
                    padding: 20px 10px;
                    text-align: center;
                    cursor: pointer;
                    transition: transform 0.2s, box-shadow 0.2s;
                }}
                .tile:hover {{
                    transform: translateY(-5px);
                    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
                }}
                .tile-icon {{
                    width: 50px;
                    height: 50px;
                    background: #4285f4;
                    color: white;
                    border-radius: 25px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 24px;
                    font-weight: bold;
                    margin: 0 auto 10px;
                }}
                .tile-title {{
                    font-size: 13px;
                    word-break: break-word;
                }}
                .add-tile .tile-icon {{
                    background: #34a853;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1><span class="highlight">Light</span></h1>
                <div class="subtitle">{self.tr['light_search_subtitle']}</div>
                <input type="text" class="search-box" placeholder="{self.tr['search_placeholder']}" autofocus id="search">
                <div class="tiles-grid" id="tiles">
                    {tiles_html}
                </div>
            </div>
            <script>
                document.getElementById('search').addEventListener('keypress', function(e) {{
                    if (e.key === 'Enter' && this.value.trim()) {{
                        openInNewTab('https://www.google.com/search?q=' + encodeURIComponent(this.value.trim()));
                    }}
                }});
                
                function openInNewTab(url) {{
                    window.open(url, '_blank');
                }}
                
                function addTile() {{
                    var title = prompt('{self.tr["tile_title_prompt"]}');
                    if (title) {{
                        var url = prompt('{self.tr["tile_url_prompt"]}');
                        if (url) {{
                            if (!url.startsWith('http')) {{
                                url = 'https://' + url;
                            }}
                            window.location.href = 'light://add-tile/' + encodeURIComponent(title) + '/' + encodeURIComponent(url);
                        }}
                    }}
                }}
            </script>
        </body>
        </html>
        """
    
    def load_homepage(self):
        tab = self.current_tab()
        if tab:
            if self.homepage == "light-search":
                tab.webview.setHtml(self.get_light_search_html())
            else:
                tab.webview.setUrl(QUrl(self.homepage))
    
    def apply_saved_theme(self):
        self.set_theme(self.theme)
    
    def set_theme(self, theme):
        self.current_theme = theme
        self.theme = theme
        
        if theme == "dark":
            self.apply_dark_theme()
        else:
            self.apply_light_theme()
        
        if hasattr(self, 'icon_label'):
            self.icon_label.update_display()
        
        for i in range(self.tabs.count()):
            tab = self.tabs.widget(i)
            if tab and tab.webview.url().toString() == "":
                tab.webview.setHtml(self.get_light_search_html())
        
        self.save_all_settings()
    
    def apply_light_theme(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #ffffff; }
            QWidget { background-color: #ffffff; color: #333333; }
            QTabWidget::pane { border: 1px solid #ddd; background: white; }
            QTabBar::tab { 
                background: #f5f5f5; 
                padding: 8px 15px; 
                margin-right: 2px; 
                color: #333;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected { 
                background: white; 
                border-bottom: 2px solid #4285f4; 
            }
            QTabBar::tab:hover { background: #e8e8e8; }
            QTabBar::close-button:hover { 
                background: #ff4444; 
                border-radius: 10px;
            }
            QLineEdit {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 20px;
                padding: 8px 15px;
                font-size: 14px;
                color: #333333;
            }
            QLineEdit:focus { border: 1px solid #4285f4; }
            QPushButton {
                background-color: #f5f5f5;
                border: 1px solid #ddd;
                border-radius: 17px;
                color: #333333;
            }
            QPushButton:hover { background-color: #e8e8e8; }
            QLabel { color: #333333; }
            QMenu {
                background-color: white;
                border: 1px solid #ddd;
            }
            QMenu::item:selected { background-color: #e8e8e8; }
        """)
    
    def apply_dark_theme(self):
        self.setStyleSheet("""
            QMainWindow { background-color: #1e1e1e; }
            QWidget { background-color: #1e1e1e; color: #ffffff; }
            QTabWidget::pane { border: 1px solid #555; background: #1e1e1e; }
            QTabBar::tab { 
                background: #2d2d2d; 
                padding: 8px 15px; 
                margin-right: 2px; 
                color: #fff;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
            }
            QTabBar::tab:selected { 
                background: #1e1e1e; 
                border-bottom: 2px solid #4285f4; 
            }
            QTabBar::tab:hover { background: #3d3d3d; }
            QTabBar::close-button:hover { 
                background: #ff4444; 
                border-radius: 10px;
            }
            QLineEdit {
                background-color: #2d2d2d;
                border: 1px solid #555;
                border-radius: 20px;
                padding: 8px 15px;
                font-size: 14px;
                color: #ffffff;
            }
            QLineEdit:focus { border: 1px solid #4285f4; }
            QPushButton {
                background-color: #2d2d2d;
                border: 1px solid #555;
                border-radius: 17px;
                color: #ffffff;
            }
            QPushButton:hover { background-color: #3d3d3d; }
            QLabel { color: #ffffff; }
            QMenu {
                background-color: #2d2d2d;
                color: #ffffff;
                border: 1px solid #555;
            }
            QMenu::item:selected { background-color: #3d3d3d; }
        """)
    
    def show_notification(self, message):
        self.url_bar.setPlaceholderText(message)
        if self.current_theme == "dark":
            self.url_bar.setStyleSheet("""
                QLineEdit {
                    background-color: #1b5e20;
                    border: 1px solid #4caf50;
                    border-radius: 20px;
                    padding: 8px 15px;
                    color: #ffffff;
                }
            """)
        else:
            self.url_bar.setStyleSheet("""
                QLineEdit {
                    background-color: #e8f5e9;
                    border: 1px solid #4caf50;
                    border-radius: 20px;
                    padding: 8px 15px;
                }
            """)
        QTimer.singleShot(2000, self.reset_url_bar_style)
    
    def reset_url_bar_style(self):
        if self.current_theme == "dark":
            self.url_bar.setStyleSheet("""
                QLineEdit {
                    background-color: #2d2d2d;
                    border: 1px solid #555;
                    border-radius: 20px;
                    padding: 8px 15px;
                    color: #ffffff;
                }
                QLineEdit:focus { border: 1px solid #4285f4; }
            """)
        else:
            self.url_bar.setStyleSheet("""
                QLineEdit {
                    background-color: white;
                    border: 1px solid #ddd;
                    border-radius: 20px;
                    padding: 8px 15px;
                    color: #333333;
                }
                QLineEdit:focus { border: 1px solid #4285f4; }
            """)
        self.url_bar.setPlaceholderText(self.tr["url_placeholder"])
    
    def choose_homepage(self):
        dialog = HomePageDialog(self.homepage, self.tr, self)
        if dialog.exec_() == QDialog.Accepted:
            self.homepage = dialog.get_homepage()
            self.save_all_settings()
            self.load_homepage()
    
    def choose_download_folder(self):
        folder = QFileDialog.getExistingDirectory(self, self.tr["download_folder"], self.download_path)
        if folder:
            self.download_path = folder
            QWebEngineProfile.defaultProfile().setDownloadPath(folder)
            self.download_button.setToolTip(self.tr["downloads_tooltip"].format(path=folder))
            self.save_all_settings()
    
    def clear_data(self):
        profile = QWebEngineProfile.defaultProfile()
        profile.cookieStore().deleteAllCookies()
        profile.clearHttpCache()
        self.show_notification(self.tr["data_cleared"])
    
    def load_url(self):
        tab = self.current_tab()
        if tab:
            text = self.url_bar.text().strip()
            if text:
                if text.startswith("light://add-tile/"):
                    parts = text.replace("light://add-tile/", "").split("/")
                    if len(parts) >= 2:
                        from urllib.parse import unquote
                        title = unquote(parts[0])
                        url = unquote(parts[1])
                        self.tiles.append({"title": title, "url": url})
                        self.save_all_settings()
                        self.show_notification(self.tr["tile_added"].format(title=title))
                        self.load_homepage()
                elif '.' in text and ' ' not in text and not text.startswith(('http://', 'https://')):
                    url = 'https://' + text
                elif text.startswith(('http://', 'https://')):
                    url = text
                else:
                    url = 'https://www.google.com/search?q=' + urllib.parse.quote(text)
                
                if not text.startswith("light://"):
                    tab.webview.setUrl(QUrl(url))
    
    def open_downloads_folder(self):
        if os.path.exists(self.download_path):
            os.startfile(self.download_path)
        else:
            os.startfile(self.downloads_folder)
    
    def show_settings_menu(self):
        self.settings_menu.exec_(self.settings_button.mapToGlobal(self.settings_button.rect().bottomLeft()))

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setApplicationName("Light")
    
    try:
        window = LightBrowser()
        window.show()
        sys.exit(app.exec_())
    except Exception as e:
        QMessageBox.critical(None, "Ошибка", f"Не удалось запустить браузер:\n{str(e)}")