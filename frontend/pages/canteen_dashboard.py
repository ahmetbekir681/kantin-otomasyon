
from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QMessageBox
)
from PySide6.QtCore import Qt

from decimal import Decimal, InvalidOperation
import uuid


class CanteenDashboard(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api = api_client
        self.current_card_uid = None
        self.logout_callback = None

        self.setObjectName("canteenDashboard")
        self.setWindowTitle("Kantin Otomasyonu - Kantin Personeli")

        self.resize(1100, 850)
        self.setMinimumSize(950, 750)

        self.setStyleSheet("""
            QWidget#canteenDashboard {
                background-color: #F4F7FB;
                font-family: "Segoe UI";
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

            QLabel#sideInfo {
                color: #AFC1DC;
                font-size: 13px;
            }

            QLabel#menuTitle {
                color: #91A4C2;
                font-size: 11px;
                font-weight: bold;
            }

            QPushButton#menuButton {
                background-color: #29436B;
                color: #FFFFFF;
                text-align: left;
                padding: 12px;
                min-height: 28px;
                border: none;
                border-radius: 8px;
                font-size: 14px;
            }

            QPushButton#logoutButton {
                background-color: transparent;
                color: #DCE6F5;
                text-align: left;
                padding: 12px;
                min-height: 28px;
                border: none;
                border-radius: 8px;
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

            QFrame#mainCard {
                background-color: #FFFFFF;
                border: 1px solid #E5EAF1;
                border-radius: 14px;
            }

            QLabel#sectionTitle {
                color: #172B4D;
                font-size: 19px;
                font-weight: bold;
            }

            QLabel#fieldLabel {
                color: #475569;
                font-size: 13px;
                font-weight: bold;
            }

            QLabel#studentName {
                color: #172B4D;
                font-size: 18px;
                font-weight: bold;
            }

            QLabel#balanceLabel {
                color: #16A34A;
                font-size: 23px;
                font-weight: bold;
            }

            QLineEdit {
                background-color: #F8FAFC;
                border: 1px solid #DCE3EC;
                border-radius: 9px;
                padding: 8px 14px;
                min-height: 42px;
                color: #172B4D;
                font-size: 15px;
                selection-background-color: #2563EB;
            }

            QLineEdit:focus {
                border: 1px solid #2563EB;
                background-color: #FFFFFF;
            }

            QLineEdit::placeholder {
                color: #94A3B8;
            }

            QPushButton#scanButton {
                background-color: #2563EB;
                color: #FFFFFF;
                border: none;
                border-radius: 9px;
                min-height: 48px;
                padding: 5px 14px;
                font-size: 14px;
                font-weight: bold;
            }

            QPushButton#scanButton:hover {
                background-color: #1D4ED8;
            }

            QPushButton#purchaseButton {
                background-color: #16A34A;
                color: #FFFFFF;
                border: none;
                border-radius: 9px;
                min-height: 52px;
                padding: 5px 14px;
                font-size: 15px;
                font-weight: bold;
            }

            QPushButton#purchaseButton:hover {
                background-color: #15803D;
            }

            QPushButton:disabled {
                background-color: #94A3B8;
                color: #FFFFFF;
            }
        """)

        self.create_ui()

    def create_ui(self):
        main_layout = QHBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # SOL MENÜ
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

        side_info = QLabel("KANTİN PERSONELİ")
        side_info.setObjectName("sideInfo")
        side_layout.addWidget(side_info)

        side_layout.addSpacing(15)

        menu_title = QLabel("ANA MENÜ")
        menu_title.setObjectName("menuTitle")
        side_layout.addWidget(menu_title)

        menu_button = QPushButton("▣   Kartlı Satış")
        menu_button.setObjectName("menuButton")
        menu_button.setCursor(Qt.PointingHandCursor)
        side_layout.addWidget(menu_button)

        side_layout.addStretch()

        # CIKIS BUTONU
        logout_button = QPushButton("↪   Çıkış")
        logout_button.setObjectName("logoutButton")
        logout_button.setCursor(Qt.PointingHandCursor)
        logout_button.clicked.connect(self.logout)
        side_layout.addWidget(logout_button)

        footer = QLabel("Güvenli Kantin Sistemi")
        footer.setStyleSheet(
            "color: #91A4C2; font-size: 11px;"
        )
        side_layout.addWidget(footer)

        sidebar.setLayout(side_layout)

        # SAĞ ANA ALAN
        content = QWidget()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(35, 30, 35, 30)
        content_layout.setSpacing(20)

        # ÜST BAŞLIK
        header = QHBoxLayout()

        title_area = QVBoxLayout()
        title_area.setSpacing(7)

        title = QLabel("Kartlı Satış İşlemi")
        title.setObjectName("pageTitle")

        subtitle = QLabel(
            "Öğrenci kartını okutun ve alışveriş tutarını girin."
        )
        subtitle.setObjectName("subtitle")

        title_area.addWidget(title)
        title_area.addWidget(subtitle)

        header.addLayout(title_area)
        header.addStretch()

        role_label = QLabel("Kantin Personeli")
        role_label.setStyleSheet("""
            color: #172B4D;
            background-color: #FFFFFF;
            border-radius: 8px;
            padding: 12px 18px;
            font-weight: bold;
        """)

        header.addWidget(role_label)
        content_layout.addLayout(header)

        # KART OKUTMA
        card_box = QFrame()
        card_box.setObjectName("mainCard")

        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(25, 22, 25, 22)
        card_layout.setSpacing(13)

        card_title = QLabel("1. Öğrenci Kartı")
        card_title.setObjectName("sectionTitle")

        card_description = QLabel(
            "RFID kartını okuyucuya yaklaştırın veya kart UID bilgisini girin."
        )
        card_description.setObjectName("subtitle")

        self.card_input = QLineEdit()
        self.card_input.setPlaceholderText("Kart UID")
        self.card_input.returnPressed.connect(self.scan_card)

        self.scan_button = QPushButton("KARTI KONTROL ET")
        self.scan_button.setObjectName("scanButton")
        self.scan_button.setCursor(Qt.PointingHandCursor)
        self.scan_button.clicked.connect(self.scan_card)

        card_layout.addWidget(card_title)
        card_layout.addWidget(card_description)
        card_layout.addWidget(self.card_input)
        card_layout.addWidget(self.scan_button)

        card_box.setLayout(card_layout)
        content_layout.addWidget(card_box)

        # ÖĞRENCİ BİLGİLERİ
        student_box = QFrame()
        student_box.setObjectName("mainCard")

        student_layout = QVBoxLayout()
        student_layout.setContentsMargins(25, 22, 25, 22)
        student_layout.setSpacing(10)

        student_title = QLabel("2. Öğrenci Bilgileri")
        student_title.setObjectName("sectionTitle")

        self.student_name = QLabel("Henüz kart okutulmadı")
        self.student_name.setObjectName("studentName")

        self.student_class = QLabel("Sınıf: -")
        self.student_class.setObjectName("subtitle")

        self.balance_label = QLabel("Bakiye: -")
        self.balance_label.setObjectName("balanceLabel")

        student_layout.addWidget(student_title)
        student_layout.addSpacing(8)
        student_layout.addWidget(self.student_name)
        student_layout.addWidget(self.student_class)
        student_layout.addWidget(self.balance_label)

        student_box.setLayout(student_layout)
        content_layout.addWidget(student_box)

        # ALIŞVERİŞ
        purchase_box = QFrame()
        purchase_box.setObjectName("mainCard")

        purchase_layout = QVBoxLayout()
        purchase_layout.setContentsMargins(25, 22, 25, 22)
        purchase_layout.setSpacing(13)

        purchase_title = QLabel("3. Alışveriş İşlemi")
        purchase_title.setObjectName("sectionTitle")

        amount_label = QLabel("Alışveriş Tutarı (TL)")
        amount_label.setObjectName("fieldLabel")

        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("Örn: 25.00")

        self.purchase_button = QPushButton("ALIŞVERİŞİ TAMAMLA")
        self.purchase_button.setObjectName("purchaseButton")
        self.purchase_button.setCursor(Qt.PointingHandCursor)
        self.purchase_button.clicked.connect(self.complete_purchase)

        purchase_layout.addWidget(purchase_title)
        purchase_layout.addWidget(amount_label)
        purchase_layout.addWidget(self.amount_input)
        purchase_layout.addWidget(self.purchase_button)

        purchase_box.setLayout(purchase_layout)
        content_layout.addWidget(purchase_box)

        content_layout.addStretch()

        content.setLayout(content_layout)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content)

        self.setLayout(main_layout)

    def scan_card(self):
        card_uid = self.card_input.text().strip().upper()

        if not card_uid:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Lütfen kart UID bilgisini girin."
            )
            return

        self.scan_button.setEnabled(False)

        try:
            result = self.api.get_card(card_uid)
        except Exception as error:
            QMessageBox.critical(
                self,
                "Bağlantı Hatası",
                str(error)
            )
            return
        finally:
            self.scan_button.setEnabled(True)

        if not result["success"]:
            self.current_card_uid = None
            self.student_name.setText("Öğrenci bulunamadı")
            self.student_class.setText("Sınıf: -")
            self.balance_label.setText("Bakiye: -")

            QMessageBox.warning(
                self,
                "Kart Hatası",
                result["message"]
            )
            return

        data = result["data"]
        student = data.get("student", data)

        first_name = student.get("first_name", "")
        last_name = student.get("last_name", "")
        classroom = student.get("classroom", "-")

        full_name = f"{first_name} {last_name}".strip()

        if not full_name:
            full_name = student.get("name", "Öğrenci")

        balance = data.get("balance", student.get("balance", 0))

        self.current_card_uid = card_uid

        self.student_name.setText(full_name)
        self.student_class.setText(f"Sınıf: {classroom}")
        self.balance_label.setText(f"Bakiye: {balance} TL")

        QMessageBox.information(
            self,
            "Kart Bulundu",
            f"{full_name} adlı öğrencinin kartı başarıyla bulundu."
        )

    def complete_purchase(self):
        if not self.current_card_uid:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Önce geçerli bir öğrenci kartı okutmalısınız."
            )
            return

        amount_text = self.amount_input.text().strip().replace(",", ".")

        try:
            amount = Decimal(amount_text)

            if not amount.is_finite() or amount <= 0:
                raise InvalidOperation

            if amount.as_tuple().exponent < -2:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            QMessageBox.warning(
                self,
                "Geçersiz Tutar",
                "Lütfen geçerli bir tutar girin. Örnek: 25.00"
            )
            return

        confirmation = QMessageBox.question(
            self,
            "Alışveriş Onayı",
            f"{amount:.2f} TL tutarında alışveriş yapılacak. Onaylıyor musunuz?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirmation != QMessageBox.Yes:
            return

        self.purchase_button.setEnabled(False)
        self.purchase_button.setText("İŞLEM YAPILIYOR...")

        try:
            result = self.api.purchase(
                self.current_card_uid,
                amount,
                str(uuid.uuid4())
            )
        except Exception as error:
            QMessageBox.critical(
                self,
                "Bağlantı Hatası",
                str(error)
            )
            return
        finally:
            self.purchase_button.setEnabled(True)
            self.purchase_button.setText("ALIŞVERİŞİ TAMAMLA")

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Alışveriş Başarısız",
                result["message"]
            )
            return

        QMessageBox.information(
            self,
            "İşlem Başarılı",
            "Alışveriş başarıyla tamamlandı."
        )

        self.amount_input.clear()
        self.scan_card()

    def logout(self):
        confirmation = QMessageBox.question(
            self,
            "Çıkış Onayı",
            "Oturumunuzu kapatmak istediğinize emin misiniz?",
            QMessageBox.Yes | QMessageBox.No
        )

        if confirmation == QMessageBox.Yes:
            self.current_card_uid = None

            if self.logout_callback:
                self.logout_callback()
