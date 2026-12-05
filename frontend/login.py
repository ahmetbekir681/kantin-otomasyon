
from frontend.pages.admin_dashboard import AdminDashboard
from frontend.pages.canteen_dashboard import CanteenDashboard
from frontend.api_client import APIClient

from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QMessageBox, QFrame
)
from PySide6.QtCore import Qt


class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.api = APIClient()
        self.dashboard = None

        self.setObjectName("loginWindow")
        self.setWindowTitle("Kantin Kart Otomasyonu")
        self.setFixedSize(520, 650)

        self.setStyleSheet("""
            QWidget#loginWindow {
                background-color: #172B4D;
                font-family: Segoe UI;
            }

            QFrame#loginCard {
                background-color: #FFFFFF;
                border: none;
                border-radius: 18px;
            }

            QLabel {
                background-color: transparent;
            }

            QLabel#logo {
                color: #FFFFFF;
                font-size: 17px;
                font-weight: bold;
                letter-spacing: 2px;
            }

            QLabel#mainTitle {
                color: #172B4D;
                font-size: 27px;
                font-weight: bold;
            }

            QLabel#subtitle {
                color: #718096;
                font-size: 13px;
            }

            QLabel#fieldLabel {
                color: #334155;
                font-size: 12px;
                font-weight: bold;
            }

            QLineEdit {
                background-color: #F8FAFC;
                border: 1px solid #DCE3EC;
                border-radius: 9px;
                padding: 14px;
                color: #172B4D;
                font-size: 14px;
            }

            QLineEdit:focus {
                border: 1px solid #2563EB;
                background-color: #FFFFFF;
            }

            QPushButton#loginButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
                border-radius: 9px;
                padding: 15px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton#loginButton:hover {
                background-color: #1D4ED8;
            }

            QPushButton#loginButton:disabled {
                background-color: #94A3B8;
            }

            QLabel#footer {
                color: #CBD5E1;
                font-size: 11px;
            }
        """)

        self.create_ui()

    def create_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(45, 25, 45, 20)
        main_layout.setSpacing(0)

        main_layout.addStretch()

        logo = QLabel("KANTİN KART SİSTEMİ")
        logo.setObjectName("logo")
        logo.setAlignment(Qt.AlignCenter)

        main_layout.addWidget(logo)
        main_layout.addSpacing(25)

        card = QFrame()
        card.setObjectName("loginCard")

        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(35, 38, 35, 35)
        card_layout.setSpacing(15)

        title = QLabel("Hoş Geldiniz")
        title.setObjectName("mainTitle")
        title.setAlignment(Qt.AlignCenter)

        subtitle = QLabel(
            "Devam etmek için hesabınıza giriş yapın."
        )
        subtitle.setObjectName("subtitle")
        subtitle.setAlignment(Qt.AlignCenter)

        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(20)

        username_label = QLabel("KULLANICI ADI")
        username_label.setObjectName("fieldLabel")

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText(
            "Kullanıcı adınızı girin"
        )
        self.username_input.returnPressed.connect(
            self.handle_login
        )

        card_layout.addWidget(username_label)
        card_layout.addWidget(self.username_input)

        password_label = QLabel("ŞİFRE")
        password_label.setObjectName("fieldLabel")

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText(
            "Şifrenizi girin"
        )
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(
            self.handle_login
        )

        card_layout.addWidget(password_label)
        card_layout.addWidget(self.password_input)

        card_layout.addSpacing(15)

        self.login_button = QPushButton("GİRİŞ YAP  →")
        self.login_button.setObjectName("loginButton")
        self.login_button.setCursor(Qt.PointingHandCursor)
        self.login_button.clicked.connect(self.handle_login)

        card_layout.addWidget(self.login_button)

        card.setLayout(card_layout)

        main_layout.addWidget(card)
        main_layout.addSpacing(25)

        footer = QLabel(
            "Güvenli • Hızlı • Kolay Yönetim\n"
            "Kantin Kart Otomasyon Sistemi"
        )
        footer.setObjectName("footer")
        footer.setAlignment(Qt.AlignCenter)

        main_layout.addWidget(footer)
        main_layout.addStretch()

        self.setLayout(main_layout)

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()

        if not username or not password:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Kullanıcı adı ve şifre boş olamaz."
            )
            return

        self.login_button.setEnabled(False)
        self.login_button.setText("GİRİŞ YAPILIYOR...")

        result = self.api.login(username, password)

        self.login_button.setEnabled(True)
        self.login_button.setText("GİRİŞ YAP  →")

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Giriş Başarısız",
                result["message"]
            )
            return

        role = result["role"]

        if role == "ADMIN":
            self.dashboard = AdminDashboard(self.api)

        elif role == "CANTEEN_STAFF":
            self.dashboard = CanteenDashboard(self.api)

        else:
            self.api.clear_session()

            QMessageBox.warning(
                self,
                "Hata",
                "Geçersiz kullanıcı rolü."
            )
            return

        # DASHBOARD'A LOGOUT CALLBACK VER
        self.dashboard.logout_callback = self.handle_logout

        self.dashboard.show()
        self.hide()

    def handle_logout(self):
        # TOKEN VE ROLU TEMIZLE
        self.api.clear_session()

        # ESKI DASHBOARD REFERANSINI TEMIZLE
        old_dashboard = self.dashboard
        self.dashboard = None

        if old_dashboard is not None:
            old_dashboard.close()

        # GIRIS EKRANINI HAZIRLA
        self.password_input.clear()
        self.username_input.clear()

        self.show()
        self.raise_()
        self.activateWindow()
        self.username_input.setFocus()
