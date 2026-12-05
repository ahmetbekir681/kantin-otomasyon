
from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QHBoxLayout,
    QPushButton, QFrame, QGridLayout, QMessageBox
)
from PySide6.QtCore import Qt

from frontend.pages.student_management import StudentManagement
from frontend.pages.deposit_management import DepositManagement
from frontend.pages.card_management import CardManagement
from frontend.pages.transaction_history import TransactionHistory
from frontend.pages.report_management import ReportManagement


class AdminDashboard(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api = api_client

        self.student_window = None
        self.deposit_window = None
        self.card_window = None
        self.transaction_window = None
        self.report_window = None
        self.logout_callback = None

        self.setObjectName("adminDashboard")
        self.setWindowTitle("Kantin Otomasyonu - Yönetici Paneli")
        self.resize(1200, 750)
        self.setMinimumSize(1000, 650)

        self.setStyleSheet("""
            QWidget#adminDashboard {
                background-color: #F4F7FB;
                font-family: Segoe UI;
            }

            QLabel {
                background-color: transparent;
                border: none;
            }

            QFrame#sidebar {
                background-color: #172B4D;
                border: none;
            }

            QLabel#logo {
                color: #FFFFFF;
                font-size: 21px;
                font-weight: bold;
            }

            QLabel#menuTitle {
                color: #91A4C2;
                font-size: 11px;
                font-weight: bold;
            }

            QPushButton#menuButton {
                background-color: transparent;
                color: #DCE6F5;
                text-align: left;
                padding: 13px;
                border: none;
                border-radius: 7px;
                font-size: 14px;
            }

            QPushButton#menuButton:hover {
                background-color: #29436B;
            }

            QPushButton#logoutButton {
                background-color: transparent;
                color: #DCE6F5;
                text-align: left;
                padding: 13px;
                border: none;
                border-radius: 7px;
                font-size: 14px;
            }

            QPushButton#logoutButton:hover {
                background-color: #29436B;
            }

            QLabel#pageTitle {
                color: #172B4D;
                font-size: 27px;
                font-weight: bold;
            }

            QLabel#subtitle {
                color: #718096;
                font-size: 13px;
            }

            QLabel#adminLabel {
                color: #172B4D;
                background-color: #FFFFFF;
                border-radius: 8px;
                padding: 12px 20px;
                font-weight: bold;
            }

            QFrame#statCard {
                background-color: #FFFFFF;
                border: 1px solid #E5EAF1;
                border-radius: 12px;
            }

            QLabel#statIcon {
                color: #2563EB;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#statTitle {
                color: #718096;
                font-size: 13px;
            }

            QLabel#statValue {
                color: #172B4D;
                font-size: 27px;
                font-weight: bold;
            }

            QFrame#contentCard {
                background-color: #FFFFFF;
                border: 1px solid #E5EAF1;
                border-radius: 12px;
            }

            QLabel#sectionTitle {
                color: #172B4D;
                font-size: 20px;
                font-weight: bold;
            }

            QPushButton#actionButton {
                background-color: #2563EB;
                color: #FFFFFF;
                padding: 13px;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#actionButton:hover {
                background-color: #1D4ED8;
            }

            QLabel#infoTitle {
                color: #172B4D;
                font-size: 17px;
                font-weight: bold;
            }

            QLabel#infoText {
                color: #718096;
                font-size: 13px;
            }
        """)

        self.create_ui()

    # OGRENCI YONETIMI
    def open_student_management(self):
        try:
            if self.student_window is None:
                self.student_window = StudentManagement(self.api)

            self.student_window.show()
            self.student_window.raise_()
            self.student_window.activateWindow()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Öğrenci Yönetimi Hatası",
                f"Öğrenci ekranı açılamadı:\n{error}"
            )
            print("ÖĞRENCİ YÖNETİMİ HATASI:", error)

    # PARA YUKLEME
    def open_deposit_management(self):
        try:
            if self.deposit_window is None:
                self.deposit_window = DepositManagement(self.api)

            self.deposit_window.show()
            self.deposit_window.raise_()
            self.deposit_window.activateWindow()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Para Yükleme Hatası",
                f"Para yükleme ekranı açılamadı:\n{error}"
            )
            print("PARA YÜKLEME HATASI:", error)

    # KART YONETIMI
    def open_card_management(self):
        try:
            if self.card_window is None:
                self.card_window = CardManagement(self.api)

            self.card_window.show()
            self.card_window.raise_()
            self.card_window.activateWindow()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Kart Yönetimi Hatası",
                f"Kart ekranı açılamadı:\n{error}"
            )
            print("KART YÖNETİMİ HATASI:", error)

    # ISLEM GECMISI
    def open_transaction_history(self):
        try:
            if self.transaction_window is None:
                self.transaction_window = TransactionHistory(self.api)

            self.transaction_window.show()
            self.transaction_window.raise_()
            self.transaction_window.activateWindow()

        except Exception as error:
            QMessageBox.critical(
                self,
                "İşlem Geçmişi Hatası",
                f"İşlem geçmişi açılamadı:\n{error}"
            )
            print("İŞLEM GEÇMİŞİ HATASI:", error)

    # RAPORLAR
    def open_report_management(self):
        try:
            if self.report_window is None:
                self.report_window = ReportManagement(self.api)

            self.report_window.load_summary()
            self.report_window.show()
            self.report_window.raise_()
            self.report_window.activateWindow()

        except Exception as error:
            QMessageBox.critical(
                self,
                "Rapor Hatası",
                f"Rapor ekranı açılamadı:\n{error}"
            )
            print("RAPOR HATASI:", error)

    # CIKIS
    def logout(self):
        confirmation = QMessageBox.question(
            self,
            "Çıkış Onayı",
            "Oturumunuzu kapatmak istediğinize emin misiniz?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirmation == QMessageBox.Yes:
            if self.logout_callback:
                self.logout_callback()

    # ANA ARAYUZ
    def create_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SOL MENU
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(245)

        side_layout = QVBoxLayout()
        side_layout.setContentsMargins(20, 30, 20, 25)
        side_layout.setSpacing(12)

        logo = QLabel("KANTİN\nOTOMASYONU")
        logo.setObjectName("logo")
        logo.setWordWrap(True)

        side_layout.addWidget(logo)
        side_layout.addSpacing(35)

        menu_title = QLabel("ANA MENÜ")
        menu_title.setObjectName("menuTitle")
        side_layout.addWidget(menu_title)

        menu_items = [
            "⌂   Genel Bakış",
            "♙   Öğrenci Yönetimi",
            "▣   Kart İşlemleri",
            "₺   Para Yükleme",
            "⇄   İşlem Geçmişi",
            "▤   Raporlar"
        ]

        for item in menu_items:
            button = QPushButton(item)
            button.setObjectName("menuButton")
            button.setCursor(Qt.PointingHandCursor)

            if "Öğrenci Yönetimi" in item:
                button.clicked.connect(self.open_student_management)

            elif "Para Yükleme" in item:
                button.clicked.connect(self.open_deposit_management)

            elif "Kart İşlemleri" in item:
                button.clicked.connect(self.open_card_management)

            elif "İşlem Geçmişi" in item:
                button.clicked.connect(self.open_transaction_history)

            elif "Raporlar" in item:
                button.clicked.connect(self.open_report_management)

            side_layout.addWidget(button)

        side_layout.addStretch()

        # CIKIS BUTONU
        logout_button = QPushButton("↪   Çıkış")
        logout_button.setObjectName("logoutButton")
        logout_button.setCursor(Qt.PointingHandCursor)
        logout_button.clicked.connect(self.logout)

        side_layout.addWidget(logout_button)

        sidebar.setLayout(side_layout)

        # SAG ANA ALAN
        content = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(35, 30, 35, 30)
        content_layout.setSpacing(22)

        # UST BASLIK
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(8)

        page_title = QLabel("Genel Bakış")
        page_title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Kantin otomasyon sisteminin genel durumunu görüntüleyin."
        )
        subtitle.setObjectName("subtitle")

        title_area.addWidget(page_title)
        title_area.addWidget(subtitle)

        header.addLayout(title_area)
        header.addStretch()

        admin_label = QLabel("Yönetici")
        admin_label.setObjectName("adminLabel")
        header.addWidget(admin_label)

        content_layout.addLayout(header)

        # ISTATISTIK KARTLARI
        stats_layout = QGridLayout()
        stats_layout.setSpacing(16)

        stats_layout.setColumnStretch(0, 1)
        stats_layout.setColumnStretch(1, 1)

        stats = [
            ("TOPLAM ÖĞRENCİ", "0", "♙"),
            ("KAYITLI KART", "0", "▣")
        ]

        for index, (name, value, symbol) in enumerate(stats):
            card = QFrame()
            card.setObjectName("statCard")

            card_layout = QVBoxLayout()
            card_layout.setContentsMargins(20, 20, 20, 20)
            card_layout.setSpacing(12)

            icon = QLabel(symbol)
            icon.setObjectName("statIcon")

            stat_title = QLabel(name)
            stat_title.setObjectName("statTitle")

            stat_value = QLabel(value)
            stat_value.setObjectName("statValue")

            card_layout.addWidget(icon)
            card_layout.addWidget(stat_title)
            card_layout.addWidget(stat_value)

            card.setLayout(card_layout)
            stats_layout.addWidget(card, 0, index)

        content_layout.addLayout(stats_layout)

        # HIZLI ISLEMLER
        section_title = QLabel("Hızlı İşlemler")
        section_title.setObjectName("sectionTitle")
        content_layout.addWidget(section_title)

        actions_card = QFrame()
        actions_card.setObjectName("contentCard")

        actions_layout = QGridLayout()
        actions_layout.setContentsMargins(22, 22, 22, 22)
        actions_layout.setSpacing(15)

        actions = [
            "＋  Öğrenci Ekle",
            "▣  Kart Tanımla",
            "₺  Para Yükle",
            "⇄  İşlemleri Görüntüle"
        ]

        for index, action in enumerate(actions):
            button = QPushButton(action)
            button.setObjectName("actionButton")
            button.setMinimumHeight(55)
            button.setCursor(Qt.PointingHandCursor)

            if "Öğrenci Ekle" in action:
                button.clicked.connect(self.open_student_management)

            elif "Para Yükle" in action:
                button.clicked.connect(self.open_deposit_management)

            elif "Kart Tanımla" in action:
                button.clicked.connect(self.open_card_management)

            elif "İşlemleri Görüntüle" in action:
                button.clicked.connect(self.open_transaction_history)

            actions_layout.addWidget(
                button,
                index // 2,
                index % 2
            )

        actions_card.setLayout(actions_layout)
        content_layout.addWidget(actions_card)

        # SISTEM BILGISI
        info_card = QFrame()
        info_card.setObjectName("contentCard")

        info_layout = QVBoxLayout()
        info_layout.setContentsMargins(22, 20, 22, 20)
        info_layout.setSpacing(12)

        info_title = QLabel("Sistem Bilgisi")
        info_title.setObjectName("infoTitle")

        info_text = QLabel(
            "Kantin Kart Otomasyon Sistemi\n"
            "Yönetim paneline hoş geldiniz."
        )
        info_text.setObjectName("infoText")

        info_layout.addWidget(info_title)
        info_layout.addWidget(info_text)

        info_card.setLayout(info_layout)
        content_layout.addWidget(info_card)

        content_layout.addStretch()

        content.setLayout(content_layout)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

        self.setLayout(main_layout)
