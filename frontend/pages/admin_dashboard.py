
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

            QFrame#championCard {
                background-color: #FFFDF5;
                border: 1px solid #F2D58A;
                border-radius: 14px;
            }

            QLabel#championEyebrow {
                color: #A77916;
                font-size: 12px;
                font-weight: bold;
            }

            QLabel#championTitle {
                color: #172B4D;
                font-size: 21px;
                font-weight: bold;
            }

            QLabel#championName {
                color: #8A5A08;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#championDetail {
                color: #64748B;
                font-size: 13px;
            }

            QLabel#championAmount {
                color: #15803D;
                font-size: 25px;
                font-weight: bold;
            }

            QLabel#championStatus {
                color: #64748B;
                font-size: 13px;
            }
        """)

        self.create_ui()
        self.load_dashboard_stats()
        self.load_top_spender()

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

    # DASHBOARD ISTATISTIKLERI
    def load_dashboard_stats(self):
        try:
            result = self.api.get_summary_report()

            if not result.get("success"):
                self.total_students_value.setText("Hata")
                self.total_cards_value.setText("Hata")

                print(
                    "DASHBOARD ISTATISTIKLERI ALINAMADI:",
                    result.get("message", "Bilinmeyen hata")
                )
                return

            data = result.get("data", {})

            self.total_students_value.setText(
                str(data.get("total_students", 0))
            )

            self.total_cards_value.setText(
                str(data.get("total_cards", 0))
            )

        except Exception as error:
            self.total_students_value.setText("Hata")
            self.total_cards_value.setText("Hata")
            print("DASHBOARD ISTATISTIK HATASI:", error)

    # GECEN AYIN ALISVERIS SAMPIYONU
    def load_top_spender(self):
        try:
            result = self.api.get_last_month_top_spender()

            if not result.get("success"):
                self.champion_name.setText("Bilgi alınamadı")
                self.champion_detail.setText(
                    result.get("message", "Bir hata oluştu.")
                )
                self.champion_amount.setText("-")
                self.champion_period.setText("")
                return

            data = result.get("data", {})

            if not data.get("has_data"):
                self.champion_name.setText("Henüz şampiyon yok")
                self.champion_detail.setText(
                    data.get(
                        "message",
                        "Geçen ay alışveriş yapan öğrenci bulunamadı."
                    )
                )
                self.champion_amount.setText("-")
                self.champion_period.setText("")
                return

            month_names = [
                "Ocak", "Şubat", "Mart", "Nisan",
                "Mayıs", "Haziran", "Temmuz", "Ağustos",
                "Eylül", "Ekim", "Kasım", "Aralık"
            ]

            month_number = int(data.get("month", 1))
            month_name = month_names[month_number - 1]
            year = data.get("year", "")

            student_name = data.get("student_name", "İsimsiz öğrenci")
            classroom = data.get("classroom") or "Sınıf bilgisi yok"
            total_spent = float(data.get("total_spent", 0))

            self.champion_name.setText(f"🏆  {student_name}")
            self.champion_detail.setText(
                f"Sınıf: {classroom}  |  Geçen ayın en yüksek alışveriş tutarı"
            )
            self.champion_amount.setText(
                f"{total_spent:,.2f} TL".replace(",", "X").replace(".", ",").replace("X", ".")
            )
            self.champion_period.setText(
                f"{month_name} {year} ayının alışveriş şampiyonu"
            )

        except Exception as error:
            self.champion_name.setText("Bilgi alınamadı")
            self.champion_detail.setText(
                "Şampiyon bilgisi yüklenirken bir hata oluştu."
            )
            self.champion_amount.setText("-")
            self.champion_period.setText("")
            print("ALIŞVERİŞ ŞAMPİYONU HATASI:", error)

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
            ("TOPLAM ÖĞRENCİ", "Yükleniyor...", "♙"),
            ("KAYITLI KART", "Yükleniyor...", "▣")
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

            if index == 0:
                self.total_students_value = stat_value
            elif index == 1:
                self.total_cards_value = stat_value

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

        # GECEN AYIN ALISVERIS SAMPIYONU
        champion_card = QFrame()
        champion_card.setObjectName("championCard")

        champion_layout = QHBoxLayout()
        champion_layout.setContentsMargins(25, 22, 25, 22)
        champion_layout.setSpacing(20)

        trophy_label = QLabel("🏆")
        trophy_label.setStyleSheet(
            "font-size: 54px; background: transparent; border: none;"
        )
        trophy_label.setAlignment(Qt.AlignCenter)
        trophy_label.setMinimumWidth(75)

        champion_text_layout = QVBoxLayout()
        champion_text_layout.setSpacing(8)

        champion_eyebrow = QLabel("AYIN KANTİN ŞAMPİYONU")
        champion_eyebrow.setObjectName("championEyebrow")

        champion_title = QLabel("Geçen Ayın En Çok Alışveriş Yapanı")
        champion_title.setObjectName("championTitle")

        self.champion_name = QLabel("Yükleniyor...")
        self.champion_name.setObjectName("championName")

        self.champion_detail = QLabel("Öğrenci bilgileri getiriliyor...")
        self.champion_detail.setObjectName("championDetail")

        self.champion_period = QLabel("")
        self.champion_period.setObjectName("championStatus")

        champion_text_layout.addWidget(champion_eyebrow)
        champion_text_layout.addWidget(champion_title)
        champion_text_layout.addWidget(self.champion_name)
        champion_text_layout.addWidget(self.champion_detail)
        champion_text_layout.addWidget(self.champion_period)

        champion_layout.addWidget(trophy_label)
        champion_layout.addLayout(champion_text_layout, 1)

        amount_layout = QVBoxLayout()
        amount_layout.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        amount_layout.setSpacing(6)

        amount_caption = QLabel("TOPLAM HARCAMA")
        amount_caption.setObjectName("championEyebrow")
        amount_caption.setAlignment(Qt.AlignRight)

        self.champion_amount = QLabel("...")
        self.champion_amount.setObjectName("championAmount")
        self.champion_amount.setAlignment(Qt.AlignRight)

        amount_layout.addWidget(amount_caption)
        amount_layout.addWidget(self.champion_amount)

        champion_layout.addLayout(amount_layout)
        champion_card.setLayout(champion_layout)
        content_layout.addWidget(champion_card)

        content_layout.addStretch()

        content.setLayout(content_layout)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

        self.setLayout(main_layout)
