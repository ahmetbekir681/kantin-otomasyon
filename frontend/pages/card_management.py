
from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame,
    QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QComboBox, QTabWidget
)
from PySide6.QtCore import Qt


class CardManagement(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api = api_client
        self.students = []
        self.cards = []

        self.setWindowTitle("Kart Yönetimi")
        self.resize(1050, 750)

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

            QFrame#card {
                background-color: white;
                border: 1px solid #E5EAF1;
                border-radius: 12px;
            }

            QLineEdit, QComboBox {
                background-color: white;
                border: 1px solid #DCE3EC;
                border-radius: 8px;
                padding: 11px;
                font-size: 14px;
                color: #172B4D;
            }

            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }

            QTableWidget {
                background-color: white;
                border: none;
                gridline-color: #E5EAF1;
                color: #172B4D;
                font-size: 13px;
            }

            QHeaderView::section {
                background-color: #172B4D;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }

            QTabWidget::pane {
                border: 1px solid #E5EAF1;
                background: white;
                border-radius: 8px;
            }

            QTabBar::tab {
                background: #E8EDF5;
                padding: 12px 22px;
                margin-right: 3px;
                color: #172B4D;
            }

            QTabBar::tab:selected {
                background: #2563EB;
                color: white;
            }
        """)

        self.create_ui()
        self.load_data()

    def create_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(18)

        title = QLabel("Kart Yönetimi")
        title.setObjectName("title")

        subtitle = QLabel(
            "RFID kartlarını tanımlayın, devredin ve yönetin."
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        self.tabs = QTabWidget()

        # KART TANIMLAMA
        add_tab = QWidget()
        add_layout = QVBoxLayout(add_tab)

        add_card = QFrame()
        add_card.setObjectName("card")
        add_card_layout = QVBoxLayout(add_card)
        add_card_layout.setContentsMargins(22, 22, 22, 22)
        add_card_layout.setSpacing(15)

        add_title = QLabel("Yeni Kart Tanımla")
        add_title.setStyleSheet(
            "font-size: 19px; font-weight: bold;"
        )

        self.card_uid_input = QLineEdit()
        self.card_uid_input.setPlaceholderText(
            "RFID kartı okutun veya UID girin..."
        )

        self.student_combo = QComboBox()

        add_button = QPushButton("KARTI TANIMLA")
        add_button.clicked.connect(self.create_card)

        # KART TANIMLAMA YENİLE BUTONU
        refresh_add_button = QPushButton("YENİLE")
        refresh_add_button.setStyleSheet("""
            QPushButton {
                background-color: #64748B;
                color: white;
                border-radius: 8px;
                padding: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #475569;
            }
        """)
        refresh_add_button.clicked.connect(self.load_data)

        add_card_layout.addWidget(add_title)
        add_card_layout.addWidget(QLabel("Kart UID"))
        add_card_layout.addWidget(self.card_uid_input)
        add_card_layout.addWidget(QLabel("Öğrenci"))
        add_card_layout.addWidget(self.student_combo)
        add_card_layout.addWidget(add_button)
        add_card_layout.addWidget(refresh_add_button)

        add_layout.addWidget(add_card)
        add_layout.addStretch()

        # KART DEVRETME
        transfer_tab = QWidget()
        transfer_layout = QVBoxLayout(transfer_tab)

        transfer_card = QFrame()
        transfer_card.setObjectName("card")
        transfer_card_layout = QVBoxLayout(transfer_card)
        transfer_card_layout.setContentsMargins(22, 22, 22, 22)
        transfer_card_layout.setSpacing(15)

        transfer_title = QLabel("Kart Devret")
        transfer_title.setStyleSheet(
            "font-size: 19px; font-weight: bold;"
        )

        self.transfer_card_combo = QComboBox()
        self.new_student_combo = QComboBox()

        transfer_button = QPushButton("KARTI DEVRET")
        transfer_button.clicked.connect(self.transfer_card)

        transfer_card_layout.addWidget(transfer_title)
        transfer_card_layout.addWidget(QLabel("Devredilecek Kart"))
        transfer_card_layout.addWidget(self.transfer_card_combo)
        transfer_card_layout.addWidget(QLabel("Yeni Öğrenci"))
        transfer_card_layout.addWidget(self.new_student_combo)
        transfer_card_layout.addWidget(transfer_button)

        transfer_layout.addWidget(transfer_card)
        transfer_layout.addStretch()

        # KART LİSTESİ
        list_tab = QWidget()
        list_layout = QVBoxLayout(list_tab)

        list_card = QFrame()
        list_card.setObjectName("card")
        list_card_layout = QVBoxLayout(list_card)
        list_card_layout.setContentsMargins(15, 15, 15, 15)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "Kart ID", "Kart UID", "Öğrenci ID", "Öğrenci"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QTableWidget.SelectRows
        )

        self.table.setSelectionMode(
            QTableWidget.SingleSelection
        )

        refresh_button = QPushButton("LİSTEYİ YENİLE")
        refresh_button.clicked.connect(self.load_data)

        delete_button = QPushButton("SEÇİLİ KARTI SİL")
        delete_button.clicked.connect(self.delete_card)

        buttons = QHBoxLayout()
        buttons.addWidget(refresh_button)
        buttons.addWidget(delete_button)

        list_card_layout.addWidget(self.table)
        list_card_layout.addLayout(buttons)

        list_layout.addWidget(list_card)

        self.tabs.addTab(add_tab, "Kart Tanımla")
        self.tabs.addTab(transfer_tab, "Kart Devret")
        self.tabs.addTab(list_tab, "Kart Listesi")

        layout.addWidget(self.tabs)
        self.setLayout(layout)

        # RFID OKUYUCU ICIN UID ALANINA ODAKLAN
        self.tabs.currentChanged.connect(self.on_tab_changed)
        self.card_uid_input.setFocus()

    # SEKME DEGISTIGINDE UID ALANINA ODAKLAN
    def on_tab_changed(self, index):
        if index == 0:
            self.card_uid_input.setFocus()

    # VERİLERİ YÜKLE
    def load_data(self):
        student_result = self.api.get_students()
        card_result = self.api.get_cards()

        if not student_result["success"]:
            QMessageBox.warning(
                self, "Hata", student_result["message"]
            )
            return

        if not card_result["success"]:
            QMessageBox.warning(
                self, "Hata", card_result["message"]
            )
            return

        self.students = student_result["data"]
        self.cards = card_result["data"]

        self.fill_student_combos()
        self.fill_card_combo()
        self.display_cards()

    def fill_student_combos(self):
        self.student_combo.clear()
        self.new_student_combo.clear()

        for student in self.students:
            name = (
                f"{student['first_name']} "
                f"{student['last_name']} "
                f"({student['classroom']})"
            )

            self.student_combo.addItem(
                name, student["id"]
            )

            self.new_student_combo.addItem(
                name, student["id"]
            )

    def fill_card_combo(self):
        self.transfer_card_combo.clear()

        student_map = {
            student["id"]: student
            for student in self.students
        }

        for card in self.cards:
            student = student_map.get(card["student_id"])

            if student:
                student_name = (
                    f"{student['first_name']} "
                    f"{student['last_name']}"
                )
            else:
                student_name = "Boşta"

            self.transfer_card_combo.addItem(
                f"{card['card_uid']} - {student_name}",
                card["id"]
            )

    # KART TANIMLA
    def create_card(self):
        card_uid = self.card_uid_input.text().strip().upper()
        student_id = self.student_combo.currentData()

        if not card_uid:
            QMessageBox.warning(
                self, "Uyarı", "Kart UID girin veya okutun."
            )
            self.card_uid_input.setFocus()
            return

        if student_id is None:
            QMessageBox.warning(
                self, "Uyarı", "Önce öğrenci seçin."
            )
            return

        result = self.api.create_card(card_uid, student_id)

        if result["success"]:
            QMessageBox.information(
                self, "Başarılı",
                "Kart başarıyla tanımlandı."
            )

            self.card_uid_input.clear()
            self.load_data()
            self.card_uid_input.setFocus()

        else:
            QMessageBox.warning(
                self, "Hata", result["message"]
            )
            self.card_uid_input.setFocus()

    # KART DEVRET
    def transfer_card(self):
        card_id = self.transfer_card_combo.currentData()
        new_student_id = self.new_student_combo.currentData()

        if card_id is None or new_student_id is None:
            QMessageBox.warning(
                self, "Uyarı", "Kart ve öğrenci seçin."
            )
            return

        answer = QMessageBox.question(
            self,
            "Kart Devri",
            "Seçilen kartı yeni öğrenciye devretmek istiyor musunuz?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer != QMessageBox.Yes:
            return

        result = self.api.transfer_card(
            card_id, new_student_id
        )

        if result["success"]:
            QMessageBox.information(
                self, "Başarılı",
                "Kart devri başarıyla tamamlandı."
            )
            self.load_data()

        else:
            QMessageBox.warning(
                self, "Hata", result["message"]
            )

    # KARTLARI TABLODA GÖSTER
    def display_cards(self):
        self.table.setRowCount(len(self.cards))

        student_map = {
            student["id"]: student
            for student in self.students
        }

        for row, card in enumerate(self.cards):
            student = student_map.get(card["student_id"])

            if student:
                student_name = (
                    f"{student['first_name']} "
                    f"{student['last_name']}"
                )
            else:
                student_name = "Boşta"

            values = [
                card["id"],
                card["card_uid"],
                card["student_id"],
                student_name
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(
                    str(value) if value is not None else "-"
                )
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, column, item)

    # KART SİL
    def delete_card(self):
        selected_row = self.table.currentRow()

        if selected_row < 0:
            QMessageBox.warning(
                self, "Uyarı", "Silmek için bir kart seçin."
            )
            return

        card_id = int(
            self.table.item(selected_row, 0).text()
        )

        answer = QMessageBox.question(
            self,
            "Kart Silme",
            "Seçilen kartı silmek istiyor musunuz?",
            QMessageBox.Yes | QMessageBox.No
        )

        if answer != QMessageBox.Yes:
            return

        result = self.api.delete_card(card_id)

        if result["success"]:
            QMessageBox.information(
                self, "Başarılı",
                "Kart silindi."
            )
            self.load_data()

        else:
            QMessageBox.warning(
                self, "Hata", result["message"]
            )
