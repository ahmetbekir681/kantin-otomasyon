
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QComboBox, QMessageBox, QHeaderView, QLineEdit
)
from PySide6.QtCore import Qt


class TransactionHistory(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api = api_client

        self.setWindowTitle("İşlem Geçmişi")
        self.resize(1100, 700)

        self.setup_ui()
        self.load_transactions()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel("İşlem Geçmişi")
        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #172554;
        """)
        layout.addWidget(title)

        description = QLabel(
            "Sistemde gerçekleştirilen para yükleme ve harcama işlemleri."
        )
        description.setStyleSheet(
            "color: #64748b; font-size: 13px;"
        )
        layout.addWidget(description)

        # ARAMA VE FILTRELEME
        filter_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Öğrenci adı veya soyadı ara..."
        )
        self.search_input.setMinimumWidth(250)
        self.search_input.textChanged.connect(self.apply_filter)

        self.type_filter = QComboBox()
        self.type_filter.addItems([
            "Tüm İşlemler",
            "Para Yükleme",
            "Harcama"
        ])
        self.type_filter.currentIndexChanged.connect(
            self.apply_filter
        )

        self.refresh_button = QPushButton("Yenile")
        self.refresh_button.clicked.connect(self.load_transactions)

        filter_layout.addWidget(QLabel("Öğrenci:"))
        filter_layout.addWidget(self.search_input)
        filter_layout.addWidget(QLabel("İşlem Türü:"))
        filter_layout.addWidget(self.type_filter)
        filter_layout.addWidget(self.refresh_button)

        layout.addLayout(filter_layout)

        self.info_label = QLabel("Toplam işlem: 0")
        self.info_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #334155;
        """)
        layout.addWidget(self.info_label)

        # ISLEM TABLOSU
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            "İşlem No",
            "Öğrenci",
            "Hesap No",
            "İşlem Türü",
            "Tutar (TL)",
            "Açıklama / Tarih"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )

        self.table.setAlternatingRowColors(True)

        layout.addWidget(self.table)

        self.setStyleSheet("""
            QWidget {
                background-color: #f8fafc;
                font-family: Arial;
            }

            QPushButton {
                background-color: #1e3a8a;
                color: white;
                border: none;
                padding: 9px 18px;
                border-radius: 6px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1d4ed8;
            }

            QComboBox, QLineEdit {
                padding: 8px;
                border: 1px solid #cbd5e1;
                border-radius: 5px;
                background-color: white;
            }

            QTableWidget {
                background-color: white;
                border: 1px solid #e2e8f0;
                gridline-color: #e2e8f0;
            }

            QHeaderView::section {
                background-color: #e2e8f0;
                color: #1e293b;
                padding: 9px;
                font-weight: bold;
                border: none;
            }
        """)

    def load_transactions(self):
        result = self.api.get_transactions()

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Hata",
                str(result.get(
                    "message",
                    "İşlemler yüklenemedi."
                ))
            )
            return

        self.transactions = result.get("data", [])
        self.apply_filter()

    def apply_filter(self):
        if not hasattr(self, "transactions"):
            return

        search_text = self.search_input.text().strip().casefold()
        selected = self.type_filter.currentText()

        filtered = self.transactions

        # OGRENCI ADINA GORE ARAMA
        if search_text:
            filtered = [
                transaction
                for transaction in filtered
                if search_text in (
                    transaction.get("student_name") or ""
                ).casefold()
            ]

        # ISLEM TURUNE GORE FILTRE
        if selected == "Para Yükleme":
            filtered = [
                t for t in filtered
                if t.get("transaction_type") == "DEPOSIT"
            ]

        elif selected == "Harcama":
            filtered = [
                t for t in filtered
                if t.get("transaction_type") == "PURCHASE"
            ]

        # EN YENI ISLEMLER USTTE
        filtered = sorted(
            filtered,
            key=lambda t: t.get("created_at") or "",
            reverse=True
        )

        self.show_transactions(filtered)

    def show_transactions(self, transactions):
        self.table.setRowCount(0)

        for transaction in transactions:
            row = self.table.rowCount()
            self.table.insertRow(row)

            transaction_type = transaction.get(
                "transaction_type", ""
            )

            if transaction_type == "DEPOSIT":
                type_text = "Para Yükleme"
            elif transaction_type == "PURCHASE":
                type_text = "Harcama"
            else:
                type_text = transaction_type

            amount = transaction.get("amount", 0)
            description = transaction.get("description") or "-"
            created_at = transaction.get("created_at", "")
            student_name = transaction.get("student_name") or "-"

            values = [
                transaction.get("id", ""),
                student_name,
                transaction.get("account_id", ""),
                type_text,
                f"{amount} TL",
                f"{description} | {created_at}"
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )
                self.table.setItem(row, column, item)

        self.info_label.setText(
            f"Gösterilen işlem: {len(transactions)}"
        )
