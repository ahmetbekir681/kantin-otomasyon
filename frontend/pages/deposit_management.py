
from decimal import Decimal, InvalidOperation

from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame,
    QMessageBox, QDoubleSpinBox
)
from PySide6.QtCore import Qt


class DepositManagement(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api = api_client
        self.current_student = None

        self.setWindowTitle("Para Yükleme")
        self.resize(750, 650)

        self.setStyleSheet("""
            QWidget {
                background-color: #F4F7FB;
                font-family: Segoe UI;
                color: #172B4D;
            }

            QLabel#title {
                font-size: 27px;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#subtitle {
                color: #718096;
                font-size: 13px;
            }

            QFrame#card {
                background-color: white;
                border: 1px solid #E5EAF1;
                border-radius: 12px;
            }

            QLabel#sectionTitle {
                font-size: 17px;
                font-weight: bold;
                color: #172B4D;
            }

            QLabel#infoLabel {
                color: #718096;
                font-size: 13px;
            }

            QLabel#infoValue {
                color: #172B4D;
                font-size: 16px;
                font-weight: bold;
            }

            QLabel#balance {
                color: #16A34A;
                font-size: 28px;
                font-weight: bold;
            }

            QLineEdit {
                background-color: white;
                border: 1px solid #DCE3EC;
                border-radius: 8px;
                padding: 12px;
                font-size: 14px;
                color: #172B4D;
            }

            QDoubleSpinBox {
                background-color: white;
                border: 1px solid #DCE3EC;
                border-radius: 8px;
                padding: 12px;
                font-size: 16px;
                color: #172B4D;
            }

            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 13px;
                font-weight: bold;
                font-size: 14px;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }

            QPushButton:disabled {
                background-color: #A0AEC0;
            }
        """)

        self.create_ui()

    def create_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(18)

        title = QLabel("Para Yükleme")
        title.setObjectName("title")

        subtitle = QLabel(
            "Öğrenci kartını okutun ve hesabına para yükleyin."
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # KART OKUTMA ALANI
        card_section = QFrame()
        card_section.setObjectName("card")

        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(12)

        section_title = QLabel("RFID Kart Sorgulama")
        section_title.setObjectName("sectionTitle")

        self.card_input = QLineEdit()
        self.card_input.setPlaceholderText(
            "Kartı okutun veya kart UID girin..."
        )

        self.card_input.returnPressed.connect(
            self.search_card
        )

        search_button = QPushButton("ÖĞRENCİYİ BUL")
        search_button.clicked.connect(
            self.search_card
        )

        card_layout.addWidget(section_title)
        card_layout.addWidget(self.card_input)
        card_layout.addWidget(search_button)

        card_section.setLayout(card_layout)
        layout.addWidget(card_section)

        # ÖĞRENCİ BİLGİLERİ
        self.student_card = QFrame()
        self.student_card.setObjectName("card")

        student_layout = QVBoxLayout()
        student_layout.setContentsMargins(20, 20, 20, 20)
        student_layout.setSpacing(14)

        student_title = QLabel("Öğrenci Bilgileri")
        student_title.setObjectName("sectionTitle")

        self.name_value = QLabel("-")
        self.name_value.setObjectName("infoValue")

        self.class_value = QLabel("-")
        self.class_value.setObjectName("infoValue")

        self.balance_value = QLabel("0.00 TL")
        self.balance_value.setObjectName("balance")

        student_layout.addWidget(student_title)

        student_layout.addWidget(
            self.create_info_row("Öğrenci:", self.name_value)
        )

        student_layout.addWidget(
            self.create_info_row("Sınıf:", self.class_value)
        )

        student_layout.addWidget(
            self.create_info_row("Mevcut Bakiye:", self.balance_value)
        )

        self.student_card.setLayout(student_layout)
        layout.addWidget(self.student_card)

        # PARA YÜKLEME ALANI
        deposit_card = QFrame()
        deposit_card.setObjectName("card")

        deposit_layout = QVBoxLayout()
        deposit_layout.setContentsMargins(20, 20, 20, 20)
        deposit_layout.setSpacing(14)

        deposit_title = QLabel("Para Yükleme İşlemi")
        deposit_title.setObjectName("sectionTitle")

        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0.01, 1000000)
        self.amount_input.setDecimals(2)
        self.amount_input.setSuffix(" TL")
        self.amount_input.setValue(50.00)

        self.deposit_button = QPushButton("PARA YÜKLE")
        self.deposit_button.clicked.connect(
            self.deposit_money
        )

        deposit_layout.addWidget(deposit_title)
        deposit_layout.addWidget(
            QLabel("Yüklenecek Tutar:")
        )
        deposit_layout.addWidget(self.amount_input)
        deposit_layout.addWidget(self.deposit_button)

        deposit_card.setLayout(deposit_layout)
        layout.addWidget(deposit_card)

        self.setLayout(layout)

        self.student_card.hide()

    def create_info_row(self, label_text, value_label):
        row = QHBoxLayout()

        label = QLabel(label_text)
        label.setObjectName("infoLabel")

        row.addWidget(label)
        row.addWidget(value_label)
        row.addStretch()

        container = QWidget()
        container.setLayout(row)

        return container

    # KARTI SORGULA
    def search_card(self):
        card_uid = self.card_input.text().strip()

        if not card_uid:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Lütfen kart okutun veya kart UID girin."
            )
            return

        result = self.api.get_card(card_uid)

        if not result["success"]:
            self.current_student = None
            self.student_card.hide()

            QMessageBox.warning(
                self,
                "Kart Bulunamadı",
                result["message"]
            )
            return

        self.current_student = result["data"]

        student = self.current_student

        self.name_value.setText(
            f"{student['first_name']} {student['last_name']}"
        )

        self.class_value.setText(
            student["classroom"]
        )

        self.balance_value.setText(
            f"{Decimal(str(student['balance'])):.2f} TL"
        )

        self.student_card.show()

    # PARA YÜKLE
    def deposit_money(self):
        if self.current_student is None:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Önce öğrenci kartını okutun."
            )
            return

        amount = Decimal(str(self.amount_input.value()))

        if amount <= 0:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Yüklenecek tutar sıfırdan büyük olmalıdır."
            )
            return

        student_name = (
            f"{self.current_student['first_name']} "
            f"{self.current_student['last_name']}"
        )

        answer = QMessageBox.question(
            self,
            "Para Yükleme Onayı",
            f"{student_name} öğrencisinin hesabına "
            f"{amount:.2f} TL yüklensin mi?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer != QMessageBox.Yes:
            return

        self.deposit_button.setEnabled(False)

        result = self.api.deposit(
            student_id=self.current_student["student_id"],
            amount=amount
        )

        self.deposit_button.setEnabled(True)

        if result["success"]:
            data = result["data"]

            self.balance_value.setText(
                f"{Decimal(str(data['new_balance'])):.2f} TL"
            )

            self.current_student["balance"] = data["new_balance"]

            QMessageBox.information(
                self,
                "Başarılı",
                f"Para yükleme işlemi tamamlandı.\n\n"
                f"Öğrenci: {data['student_name']}\n"
                f"Yüklenen: {data['loaded_amount']} TL\n"
                f"Yeni Bakiye: {data['new_balance']} TL"
            )

            self.amount_input.setValue(50.00)

        else:
            QMessageBox.warning(
                self,
                "İşlem Başarısız",
                result["message"]
            )
