import sys
import os
import json
import socket
from PyQt5.QtWidgets import (QApplication, QMainWindow, QLineEdit, QVBoxLayout, 
                             QWidget, QHBoxLayout, QPushButton, QLabel, QMenu,
                             QAction, QFileDialog, QDialog, QFormLayout, QDialogButtonBox,
                             QRadioButton, QGroupBox, QProgressBar, QMessageBox,
                             QTabWidget, QShortcut, QInputDialog)
from PyQt5.QtCore import QUrl, Qt, QTimer, QPropertyAnimation, QSize
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineProfile, QWebEnginePage, QWebEngineSettings
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QBrush, QKeySequence, QColor, QPen, QFont
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent
import urllib.parse

# OAuth 2.0 с демо-режимом
OAUTH_DEMO = True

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
        "light_search_subtitle": "Быстрый и удобный поиск",
        "search_placeholder": "Введите поисковый запрос...",
        "add_tile": "Добавить",
        "tile_title_prompt": "Название сайта:",
        "tile_url_prompt": "URL сайта:",
        "tile_added": "Плитка '{title}' добавлена!",
        "downloads_tooltip": "Загрузки: {path}",
        "loading": "Загрузка...",
        "error": "Ошибка",
        "browser_error": "Не удалось запустить браузер:",
        "my_account": "Мой аккаунт",
        "logged_in_as": "Вошли как: {name}",
        "not_logged_in": "Аноним",
        "save_settings": "Сохранить настройки",
        "settings_saved": "Настройки сохранены",
        "change_name": "Сменить имя",
        "login_google": "Войти через Google",
        "logout": "Выйти",
        "enter_new_name": "Введите новое имя:",
        "name_changed": "Имя изменено",
        "online": "Онлайн",
        "offline": "Офлайн",
        "oauth_success": "Вход выполнен!",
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
        "light_search_subtitle": "Fast and convenient search",
        "search_placeholder": "Enter search query...",
        "add_tile": "Add",
        "tile_title_prompt": "Site name:",
        "tile_url_prompt": "Site URL:",
        "tile_added": "Tile '{title}' added!",
        "downloads_tooltip": "Downloads: {path}",
        "loading": "Loading...",
        "error": "Error",
        "browser_error": "Failed to start browser:",
        "my_account": "My Account",
        "logged_in_as": "Logged in as: {name}",
        "not_logged_in": "Anonymous",
        "save_settings": "Save Settings",
        "settings_saved": "Settings saved",
        "change_name": "Change name",
        "login_google": "Sign in with Google",
        "logout": "Sign out",
        "enter_new_name": "Enter new name:",
        "name_changed": "Name changed",
        "online": "Online",
        "offline": "Offline",
        "oauth_success": "Login successful!",
    }
}

class AvatarWidget(QLabel):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser
        self.setFixedSize(36, 36)
        self.setCursor(Qt.PointingHandCursor)
        self.is_logged = False
        self.update_avatar()
    
    def update_avatar(self):
        pixmap = QPixmap(36, 36)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        bg_color = QColor(60, 60, 60) if self.browser.current_theme == "dark" else QColor(240, 240, 240)
        icon_color = QColor(200, 200, 200) if self.browser.current_theme == "dark" else QColor(100, 100, 100)
        
        painter.setBrush(QBrush(bg_color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(0, 0, 36, 36)
        
        if self.browser.oauth_user_info:
            # Аватар пользователя
            painter.setBrush(QBrush(QColor(66, 133, 244)))
            painter.drawEllipse(0, 0, 36, 36)
            painter.setPen(QPen(Qt.white, 2))
            painter.setFont(QFont("Arial", 16, QFont.Bold))
            name = self.browser.oauth_user_info.get("name", "U")
            painter.drawText(0, 0, 36, 36, Qt.AlignCenter, name[0].upper())
        else:
            # Аноним
            painter.setPen(icon_color)
            painter.setBrush(QBrush(icon_color))
            painter.drawEllipse(10, 6, 16, 16)
            painter.drawChord(6, 18, 24, 18, 0, 180 * 16)
        
        painter.end()
        self.setPixmap(pixmap)
    
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.browser.show_account_menu()

class WiFiIndicator(QLabel):
    def __init__(self, browser):
        super().__init__()
        self.browser = browser
        self.setFixedSize(22, 22)
        self.online = True
        self.update_indicator()
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_internet)
        self.timer.start(5000)
    
    def check_internet(self):
        try:
            socket.create_connection(("8.8.8.8", 53), timeout=2)
            self.online = True
        except:
            self.online = False
        self.update_indicator()
    
    def update_indicator(self):
        pixmap = QPixmap(22, 22)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        color = QColor(76, 175, 80) if self.online else QColor(244, 67, 54)
        painter.setPen(QPen(color, 1.5))
        painter.setBrush(Qt.NoBrush)
        
        painter.drawArc(2, 2, 18, 18, 45 * 16, 90 * 16)
        painter.drawArc(5, 5, 12, 12, 45 * 16, 90 * 16)
        painter.drawArc(8, 8, 6, 6, 45 * 16, 90 * 16)
        painter.setBrush(QBrush(color))
        painter.drawEllipse(10, 17, 2, 2)
        
        if not self.online:
            painter.setPen(QPen(QColor(244, 67, 54), 2))
            painter.drawLine(2, 2, 20, 20)
        
        painter.end()
        self.setPixmap(pixmap)
        self.setToolTip(self.browser.tr["online"] if self.online else self.browser.tr["offline"])

class OAuthDialog(QDialog):
    def __init__(self, parent=None, tr=None):
        super().__init__(parent)
        self.tr = tr or TRANSLATIONS["ru"]
        self.setWindowTitle("Google OAuth")
        self.setFixedSize(450, 550)
        
        layout = QVBoxLayout(self)
        
        if OAUTH_DEMO:
            label = QLabel("Демо-режим авторизации\n\nНажмите 'Войти' для тестового входа")
            label.setAlignment(Qt.AlignCenter)
            label.setStyleSheet("font-size: 14px; padding: 30px;")
            layout.addWidget(label)
            
            name_layout = QHBoxLayout()
            name_layout.addWidget(QLabel("Имя:"))
            self.name_input = QLineEdit("Demo User")
            name_layout.addWidget(self.name_input)
            layout.addLayout(name_layout)
            
            email_layout = QHBoxLayout()
            email_layout.addWidget(QLabel("Email:"))
            self.email_input = QLineEdit("demo@light.local")
            email_layout.addWidget(self.email_input)
            layout.addLayout(email_layout)
            
            btn = QPushButton("Войти (демо)")
            btn.clicked.connect(self.accept)
            layout.addWidget(btn)
            
            cancel = QPushButton(self.tr["cancel"])
            cancel.clicked.connect(self.reject)
            layout.addWidget(cancel)
        else:
            self.webview = QWebEngineView()
            layout.addWidget(self.webview)
            # Реальный OAuth код...
    
    def get_user_info(self):
        if OAUTH_DEMO:
            return {
                "name": self.name_input.text().strip() or "Demo User",
                "email": self.email_input.text().strip() or "demo@light.local"
            }
        return None

class FirstRunDialog(QDialog):
    def __init__(self, tr, parent=None):
        super().__init__(parent)
        self.tr = tr
        self.setWindowTitle(tr["welcome"])
        self.setFixedSize(380, 180)
        
        layout = QFormLayout(self)
        layout.addRow(QLabel(tr["enter_name"]))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText(tr["name_placeholder"])
        layout.addRow(self.name_input)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)
    
    def get_name(self):
        return self.name_input.text().strip()

class BrowserTab(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_browser = parent
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.webview = QWebEngineView()
        profile = QWebEngineProfile.defaultProfile()
        profile.setHttpUserAgent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36")
        
        settings = self.webview.page().settings()
        settings.setAttribute(QWebEngineSettings.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.JavascriptCanOpenWindows, True)
        settings.setAttribute(QWebEngineSettings.LocalStorageEnabled, True)
        
        self.webview.urlChanged.connect(self.on_url_changed)
        self.webview.titleChanged.connect(self.on_title_changed)
        self.webview.loadStarted.connect(self.on_load_started)
        self.webview.loadFinished.connect(self.on_load_finished)
        self.webview.createWindow = self.create_window
        
        layout.addWidget(self.webview)
    
    def create_window(self, t):
        return self.parent_browser.create_new_tab() if self.parent_browser else None
    
    def on_url_changed(self, url):
        if self.parent_browser and self.parent_browser.tabs.currentWidget() == self:
            self.parent_browser.url_bar.setText(url.toString())
    
    def on_title_changed(self, title):
        if self.parent_browser:
            idx = self.parent_browser.tabs.indexOf(self)
            if idx >= 0:
                self.parent_browser.tabs.setTabText(idx, title[:20] + "..." if len(title) > 20 else title)
    
    def on_load_started(self):
        if self.parent_browser:
            self.parent_browser.reload_button.setText("✕")
    
    def on_load_finished(self, ok):
        if self.parent_browser:
            self.parent_browser.reload_button.setText("↻")
            self.parent_browser.update_back_forward_buttons()

class LightBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.current_theme = "light"
        self.language = "ru"
        self.oauth_user_info = None
        
        self.setup_folders()
        self.load_all_settings()
        self.tr = TRANSLATIONS[self.language]
        
        self.setWindowTitle(self.tr["window_title"])
        self.resize(1100, 700)
        self.setMinimumSize(700, 500)
        
        if not hasattr(self, 'user_name') or not self.user_name:
            self.user_name = self.ask_user_name()
        
        profile = QWebEngineProfile.defaultProfile()
        profile.setHttpUserAgent("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0.0.0 Safari/537.36")
        profile.setDownloadPath(self.download_path)
        profile.downloadRequested.connect(self.handle_download)
        
        self.setup_ui()
        self.setup_shortcuts()
        
        screen = QApplication.primaryScreen().geometry()
        self.move((screen.width() - 1100) // 2, (screen.height() - 700) // 2)
        
        QTimer.singleShot(100, self.apply_saved_theme)
        QTimer.singleShot(500, self.play_startup_sound)
    
    def setup_folders(self):
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        self.pb_folder = os.path.join(desktop, "PB")
        self.downloads_folder = os.path.join(self.pb_folder, "Downloads")
        self.user_folder = os.path.join(self.pb_folder, "User")
        self.music_folder = os.path.join(self.pb_folder, "Music")
        for f in [self.pb_folder, self.downloads_folder, self.user_folder, self.music_folder]:
            os.makedirs(f, exist_ok=True)
    
    def load_all_settings(self):
        sf = os.path.join(self.user_folder, "settings.json")
        self.homepage = "light-search"
        self.download_path = self.downloads_folder
        self.theme = "light"
        self.language = "ru"
        self.tiles = [{"title": "ВКонтакте", "url": "https://vk.com"}]
        self.user_name = ""
        self.oauth_user_info = None
        
        if os.path.exists(sf):
            try:
                with open(sf, 'r', encoding='utf-8') as f:
                    d = json.load(f)
                    self.homepage = d.get("homepage", self.homepage)
                    self.download_path = d.get("download_path", self.download_path)
                    self.theme = d.get("theme", self.theme)
                    self.language = d.get("language", self.language)
                    self.tiles = d.get("tiles", self.tiles)
                    self.user_name = d.get("user_name", "")
                    self.oauth_user_info = d.get("oauth_user_info")
            except:
                pass
    
    def save_all_settings(self):
        sf = os.path.join(self.user_folder, "settings.json")
        try:
            with open(sf, 'w', encoding='utf-8') as f:
                json.dump({
                    "homepage": self.homepage,
                    "download_path": self.download_path,
                    "theme": self.current_theme,
                    "language": self.language,
                    "tiles": self.tiles,
                    "user_name": self.user_name,
                    "oauth_user_info": self.oauth_user_info
                }, f, ensure_ascii=False, indent=2)
        except:
            pass
    
    def handle_download(self, d):
        d.accept()
        self.show_notification(self.tr["download_started"])
    
    def play_startup_sound(self):
        sp = os.path.join(self.music_folder, "start.mp3")
        if os.path.exists(sp):
            try:
                p = QMediaPlayer()
                p.setMedia(QMediaContent(QUrl.fromLocalFile(sp)))
                p.setVolume(50)
                p.play()
            except:
                pass
    
    def ask_user_name(self):
        d = FirstRunDialog(self.tr, self)
        if d.exec_() == QDialog.Accepted:
            n = d.get_name()
            if n:
                self.user_name = n
                return n
        return self.tr["not_logged_in"]
    
    def setup_shortcuts(self):
        QShortcut("Ctrl+T", self, self.new_tab)
        QShortcut("Ctrl+W", self, self.close_current_tab)
        QShortcut("Ctrl+R", self, self.reload_page)
        QShortcut("Ctrl+L", self, self.focus_url_bar)
        QShortcut("F5", self, self.reload_page)
        QShortcut("F11", self, self.toggle_fullscreen)
    
    def setup_ui(self):
        cw = QWidget()
        self.setCentralWidget(cw)
        ml = QVBoxLayout(cw)
        ml.setContentsMargins(0, 0, 0, 0)
        ml.setSpacing(0)
        
        # Верхняя панель
        tp = QWidget()
        tp.setFixedHeight(46)
        tl = QHBoxLayout(tp)
        tl.setContentsMargins(8, 4, 8, 4)
        tl.setSpacing(6)
        
        self.back_button = QPushButton("←")
        self.back_button.setFixedSize(34, 34)
        self.back_button.clicked.connect(self.go_back)
        self.back_button.setEnabled(False)
        tl.addWidget(self.back_button)
        
        self.forward_button = QPushButton("→")
        self.forward_button.setFixedSize(34, 34)
        self.forward_button.clicked.connect(self.go_forward)
        self.forward_button.setEnabled(False)
        tl.addWidget(self.forward_button)
        
        self.reload_button = QPushButton("↻")
        self.reload_button.setFixedSize(34, 34)
        self.reload_button.clicked.connect(self.reload_page)
        tl.addWidget(self.reload_button)
        
        # Аватар
        self.avatar = AvatarWidget(self)
        tl.addWidget(self.avatar)
        
        self.user_label = QLabel(self.user_name if self.user_name else self.tr["not_logged_in"])
        self.user_label.setStyleSheet("font-size: 12px; padding: 0 4px;")
        tl.addWidget(self.user_label)
        
        # Скруглённая строка поиска
        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText(self.tr["url_placeholder"])
        self.url_bar.returnPressed.connect(self.load_url)
        self.url_bar.setFixedHeight(34)
        self.url_bar.setStyleSheet("""
            QLineEdit {
                border: 1px solid #ccc;
                border-radius: 17px;
                padding: 6px 15px;
                font-size: 13px;
                background: white;
            }
            QLineEdit:focus {
                border: 1px solid #4285f4;
            }
        """)
        tl.addWidget(self.url_bar)
        
        # Wi-Fi
        self.wifi = WiFiIndicator(self)
        tl.addWidget(self.wifi)
        
        self.download_button = QPushButton("📥")
        self.download_button.setFixedSize(34, 34)
        self.download_button.clicked.connect(self.open_downloads_folder)
        self.download_button.setToolTip(self.tr["downloads_tooltip"].format(path=self.download_path))
        tl.addWidget(self.download_button)
        
        self.settings_button = QPushButton("⚙️")
        self.settings_button.setFixedSize(34, 34)
        self.settings_button.clicked.connect(self.show_settings_menu)
        tl.addWidget(self.settings_button)
        
        ml.addWidget(tp)
        
        # Вкладки
        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.tabCloseRequested.connect(self.close_tab)
        self.tabs.currentChanged.connect(self.on_tab_changed)
        self.tabs.setDocumentMode(True)
        self.tabs.setMovable(True)
        
        nb = QPushButton("+")
        nb.setFixedSize(26, 26)
        nb.clicked.connect(self.new_tab)
        nb.setStyleSheet("font-size: 16px; font-weight: bold;")
        self.tabs.setCornerWidget(nb, Qt.TopRightCorner)
        
        ml.addWidget(self.tabs)
        
        self.new_tab()
        self.settings_menu = self.create_settings_menu()
    
    def create_settings_menu(self):
        m = QMenu(self.tr["settings_menu"], self)
        
        tm = m.addMenu(self.tr["theme"])
        tm.addAction(self.tr["light_theme"], lambda: self.set_theme("light"))
        tm.addAction(self.tr["dark_theme"], lambda: self.set_theme("dark"))
        
        lm = m.addMenu(self.tr["language"])
        lm.addAction(self.tr["russian"], lambda: self.set_language("ru"))
        lm.addAction(self.tr["english"], lambda: self.set_language("en"))
        
        m.addSeparator()
        m.addAction(self.tr["homepage"], self.choose_homepage)
        m.addAction(self.tr["download_folder"], self.choose_download_folder)
        m.addSeparator()
        m.addAction(self.tr["save_settings"], self.save_settings_manually)
        m.addAction(self.tr["clear_data"], self.clear_data)
        
        return m
    
    def show_account_menu(self):
        m = QMenu(self.tr["my_account"], self)
        
        if self.oauth_user_info:
            m.addAction(self.tr["logged_in_as"].format(name=self.oauth_user_info.get("name", ""))).setEnabled(False)
            m.addSeparator()
            m.addAction(self.tr["logout"], self.logout)
        else:
            m.addAction(self.tr["not_logged_in"]).setEnabled(False)
            m.addSeparator()
            m.addAction(self.tr["login_google"], self.start_oauth)
            m.addAction(self.tr["change_name"], self.change_name)
        
        m.exec_(self.avatar.mapToGlobal(self.avatar.rect().bottomLeft()))
    
    def start_oauth(self):
        d = OAuthDialog(self, self.tr)
        if d.exec_() == QDialog.Accepted:
            self.oauth_user_info = d.get_user_info()
            self.user_name = self.oauth_user_info.get("name", "")
            self.user_label.setText(self.user_name)
            self.avatar.update_avatar()
            self.save_all_settings()
            self.show_notification(self.tr["oauth_success"])
    
    def logout(self):
        self.oauth_user_info = None
        self.user_name = self.tr["not_logged_in"]
        self.user_label.setText(self.user_name)
        self.avatar.update_avatar()
        self.save_all_settings()
    
    def change_name(self):
        n, ok = QInputDialog.getText(self, self.tr["change_name"], self.tr["enter_new_name"], text=self.user_name)
        if ok and n.strip():
            self.user_name = n.strip()
            self.user_label.setText(self.user_name)
            self.avatar.update_avatar()
            self.save_all_settings()
            self.show_notification(self.tr["name_changed"])
    
    def set_language(self, lang):
        self.language = lang
        self.tr = TRANSLATIONS[lang]
        self.setWindowTitle(self.tr["window_title"])
        self.url_bar.setPlaceholderText(self.tr["url_placeholder"])
        self.save_all_settings()
    
    def save_settings_manually(self):
        self.save_all_settings()
        self.show_notification(self.tr["settings_saved"])
    
    def closeEvent(self, e):
        self.save_all_settings()
        e.accept()
    
    def new_tab(self, url=None):
        t = BrowserTab(self)
        idx = self.tabs.addTab(t, self.tr["new_tab"])
        self.tabs.setCurrentIndex(idx)
        
        if url:
            t.webview.setUrl(QUrl(url))
        elif self.homepage == "light-search":
            t.webview.setHtml(self.get_light_search_html())
        else:
            t.webview.setUrl(QUrl(self.homepage))
        
        return t.webview
    
    def create_new_tab(self):
        return self.new_tab()
    
    def close_current_tab(self):
        if self.tabs.count() > 1:
            self.close_tab(self.tabs.currentIndex())
    
    def close_tab(self, idx):
        if self.tabs.count() > 1:
            self.tabs.removeTab(idx)
    
    def on_tab_changed(self, idx):
        if idx >= 0:
            t = self.tabs.widget(idx)
            if t and t.webview.url():
                self.url_bar.setText(t.webview.url().toString())
            self.update_back_forward_buttons()
    
    def update_back_forward_buttons(self):
        t = self.tabs.currentWidget()
        if t:
            self.back_button.setEnabled(t.webview.history().canGoBack())
            self.forward_button.setEnabled(t.webview.history().canGoForward())
    
    def go_back(self):
        t = self.tabs.currentWidget()
        if t:
            t.webview.back()
    
    def go_forward(self):
        t = self.tabs.currentWidget()
        if t:
            t.webview.forward()
    
    def reload_page(self):
        t = self.tabs.currentWidget()
        if t:
            t.webview.reload()
    
    def focus_url_bar(self):
        self.url_bar.selectAll()
        self.url_bar.setFocus()
    
    def toggle_fullscreen(self):
        self.showFullScreen() if not self.isFullScreen() else self.showNormal()
    
    def get_light_search_html(self):
        bg = "#1e1e1e" if self.current_theme == "dark" else "#ffffff"
        txt = "#ffffff" if self.current_theme == "dark" else "#333333"
        sub = "#aaaaaa" if self.current_theme == "dark" else "#666666"
        tb = "#2d2d2d" if self.current_theme == "dark" else "#f5f5f5"
        ib = "#2d2d2d" if self.current_theme == "dark" else "#ffffff"
        ibo = "#555555" if self.current_theme == "dark" else "#dddddd"
        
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
        <html><head><meta charset="UTF-8"><style>
            * {{ margin: 0; padding: 0; box-sizing: border-box; }}
            body {{ font-family: system-ui, sans-serif; background: {bg}; color: {txt}; display: flex; justify-content: center; align-items: center; min-height: 100vh; padding: 20px; }}
            .container {{ max-width: 700px; width: 100%; text-align: center; }}
            h1 {{ font-size: 42px; margin-bottom: 8px; }}
            .highlight {{ color: #4285f4; }}
            .subtitle {{ margin-bottom: 35px; color: {sub}; font-size: 14px; }}
            .search-box {{ width: 100%; padding: 14px 18px; font-size: 15px; border: 2px solid {ibo}; border-radius: 40px; outline: none; background: {ib}; color: {txt}; margin-bottom: 35px; }}
            .search-box:focus {{ border-color: #4285f4; }}
            .tiles-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(90px, 1fr)); gap: 15px; }}
            .tile {{ background: {tb}; border-radius: 10px; padding: 18px 8px; text-align: center; cursor: pointer; transition: transform 0.15s; }}
            .tile:hover {{ transform: translateY(-4px); }}
            .tile-icon {{ width: 45px; height: 45px; background: #4285f4; color: white; border-radius: 23px; display: flex; align-items: center; justify-content: center; font-size: 22px; font-weight: bold; margin: 0 auto 8px; }}
            .tile-title {{ font-size: 12px; }}
            .add-tile .tile-icon {{ background: #34a853; }}
        </style></head>
        <body>
            <div class="container">
                <h1><span class="highlight">Light</span></h1>
                <div class="subtitle">{self.tr['light_search_subtitle']}</div>
                <input type="text" class="search-box" placeholder="{self.tr['search_placeholder']}" autofocus id="search">
                <div class="tiles-grid">{tiles_html}</div>
            </div>
            <script>
                document.getElementById('search').addEventListener('keypress', e => {{
                    if (e.key === 'Enter' && e.target.value.trim()) {{
                        openInNewTab('https://www.google.com/search?q=' + encodeURIComponent(e.target.value.trim()));
                    }}
                }});
                function openInNewTab(u) {{ window.open(u, '_blank'); }}
                function addTile() {{
                    let t = prompt('{self.tr["tile_title_prompt"]}');
                    if (t) {{
                        let u = prompt('{self.tr["tile_url_prompt"]}');
                        if (u) {{
                            if (!u.startsWith('http')) u = 'https://' + u;
                            window.location.href = 'light://add-tile/' + encodeURIComponent(t) + '/' + encodeURIComponent(u);
                        }}
                    }}
                }}
            </script>
        </body>
        </html>
        """
    
    def apply_saved_theme(self):
        self.set_theme(self.theme)
    
    def set_theme(self, theme):
        self.current_theme = theme
        if theme == "dark":
            self.setStyleSheet("""
                QMainWindow, QWidget { background: #1e1e1e; color: #fff; }
                QTabWidget::pane { border: none; }
                QTabBar::tab { background: #2d2d2d; padding: 6px 12px; color: #fff; }
                QTabBar::tab:selected { background: #3d3d3d; }
                QPushButton { background: #2d2d2d; border: 1px solid #555; border-radius: 17px; color: #fff; }
                QPushButton:hover { background: #3d3d3d; }
                QLineEdit { background: #2d2d2d; border: 1px solid #555; border-radius: 17px; padding: 6px 15px; color: #fff; }
                QMenu { background: #2d2d2d; color: #fff; border: 1px solid #555; }
                QMenu::item:selected { background: #4285f4; }
            """)
        else:
            self.setStyleSheet("""
                QMainWindow, QWidget { background: #fff; color: #333; }
                QTabWidget::pane { border: none; }
                QTabBar::tab { background: #f0f0f0; padding: 6px 12px; color: #333; }
                QTabBar::tab:selected { background: #fff; border-bottom: 2px solid #4285f4; }
                QPushButton { background: #f0f0f0; border: 1px solid #ddd; border-radius: 17px; color: #333; }
                QPushButton:hover { background: #e0e0e0; }
                QLineEdit { background: #fff; border: 1px solid #ddd; border-radius: 17px; padding: 6px 15px; color: #333; }
                QLineEdit:focus { border: 1px solid #4285f4; }
                QMenu { background: #fff; color: #333; border: 1px solid #ddd; }
                QMenu::item:selected { background: #4285f4; color: #fff; }
            """)
        self.avatar.update_avatar()
        self.wifi.update_indicator()
        self.save_all_settings()
    
    def show_notification(self, msg):
        self.url_bar.setPlaceholderText(msg)
        QTimer.singleShot(2000, lambda: self.url_bar.setPlaceholderText(self.tr["url_placeholder"]))
    
    def choose_homepage(self):
        d = QDialog(self)
        d.setWindowTitle(self.tr["homepage_settings"])
        d.setFixedSize(350, 220)
        l = QVBoxLayout(d)
        g = QGroupBox(self.tr["choose_homepage"])
        gl = QVBoxLayout(g)
        light_r = QRadioButton(self.tr["light_search"])
        google_r = QRadioButton(self.tr["google"])
        custom_r = QRadioButton(self.tr["custom_url"])
        gl.addWidget(light_r)
        gl.addWidget(google_r)
        gl.addWidget(custom_r)
        ci = QLineEdit()
        ci.setPlaceholderText("https://...")
        ci.setEnabled(False)
        custom_r.toggled.connect(ci.setEnabled)
        gl.addWidget(ci)
        l.addWidget(g)
        
        if self.homepage == "light-search":
            light_r.setChecked(True)
        elif self.homepage == "https://www.google.com":
            google_r.setChecked(True)
        else:
            custom_r.setChecked(True)
            ci.setText(self.homepage)
        
        bb = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)
        l.addWidget(bb)
        
        if d.exec_() == QDialog.Accepted:
            if light_r.isChecked():
                self.homepage = "light-search"
            elif google_r.isChecked():
                self.homepage = "https://www.google.com"
            else:
                u = ci.text().strip()
                self.homepage = ('https://' + u) if u and not u.startswith('http') else (u or "https://www.google.com")
            self.save_all_settings()
            t = self.tabs.currentWidget()
            if t:
                t.webview.setHtml(self.get_light_search_html()) if self.homepage == "light-search" else t.webview.setUrl(QUrl(self.homepage))
    
    def choose_download_folder(self):
        f = QFileDialog.getExistingDirectory(self, self.tr["download_folder"], self.download_path)
        if f:
            self.download_path = f
            QWebEngineProfile.defaultProfile().setDownloadPath(f)
            self.download_button.setToolTip(self.tr["downloads_tooltip"].format(path=f))
            self.save_all_settings()
    
    def clear_data(self):
        QWebEngineProfile.defaultProfile().cookieStore().deleteAllCookies()
        QWebEngineProfile.defaultProfile().clearHttpCache()
        self.show_notification(self.tr["data_cleared"])
    
    def load_url(self):
        t = self.tabs.currentWidget()
        if not t:
            return
        txt = self.url_bar.text().strip()
        if not txt:
            return
        
        if txt.startswith("light://add-tile/"):
            parts = txt.replace("light://add-tile/", "").split("/")
            if len(parts) >= 2:
                title = urllib.parse.unquote(parts[0])
                url = urllib.parse.unquote(parts[1])
                self.tiles.append({"title": title, "url": url})
                self.save_all_settings()
                self.show_notification(self.tr["tile_added"].format(title=title))
                t.webview.setHtml(self.get_light_search_html())
                self.url_bar.clear()
        elif '.' in txt and ' ' not in txt:
            if not txt.startswith(('http://', 'https://')):
                txt = 'https://' + txt
            t.webview.setUrl(QUrl(txt))
        else:
            t.webview.setUrl(QUrl('https://www.google.com/search?q=' + urllib.parse.quote(txt)))
    
    def open_downloads_folder(self):
        os.startfile(self.download_path if os.path.exists(self.download_path) else self.downloads_folder)
    
    def show_settings_menu(self):
        self.settings_menu.exec_(self.settings_button.mapToGlobal(self.settings_button.rect().bottomLeft()))

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setApplicationName("Light")
    try:
        w = LightBrowser()
        w.show()
        sys.exit(app.exec_())
    except Exception as e:
        QMessageBox.critical(None, "Ошибка", str(e))