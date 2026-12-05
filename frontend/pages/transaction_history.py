
from decimal import Decimal, InvalidOperation

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem,
    QComboBox, QMessageBox, QHeaderView, QLineEdit,
    QInputDialog
)
from PySide6.QtCore import Qt


class TransactionHistory(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api = api_client
        self.transactions = []
        self.visible_transactions = []

        self.setWindowTitle("İşlem Geçmişi")
        self.resize(1100, 700)

        self.setup_ui()
        self.load_transactions()

    def format_currency(self, amount):
        try:
            value = Decimal(str(amount))
            formatted = f"{value:,.2f}"
            formatted = (
                formatted
                .replace(",", "X")
                .replace(".", ",")
                .replace("X", ".")
            )
            return f"{formatted} TL"

        except (InvalidOperation, ValueError, TypeError):
            return "0,00 TL"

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

        # IADE BUTONU
        action_layout = QHBoxLayout()

        self.info_label = QLabel("Toplam işlem: 0")
        self.info_label.setStyleSheet("""
            font-size: 14px;
            font-weight: bold;
            color: #334155;
        """)

        self.refund_button = QPushButton("Seçili İşlemi İade Et")
        self.refund_button.setEnabled(False)
        self.refund_button.setStyleSheet("""
            QPushButton {
                background-color: #b91c1c;
                color: white;
                border: none;
                padding: 9px 18px;
                border-radius: 6px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #dc2626;
            }

            QPushButton:disabled {
                background-color: #94a3b8;
            }
        """)
        self.refund_button.clicked.connect(self.refund_selected_transaction)

        action_layout.addWidget(self.info_label)
        action_layout.addStretch()
        action_layout.addWidget(self.refund_button)

        layout.addLayout(action_layout)

        # ISLEM TABLOSU
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "İşlem No",
            "Öğrenci",
            "Hesap No",
            "İşlem Türü",
            "Tutar (TL)",
            "Durum",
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

        self.table.setSelectionMode(
            QTableWidget.SelectionMode.SingleSelection
        )

        self.table.setAlternatingRowColors(True)
        self.table.itemSelectionChanged.connect(
            self.update_refund_button
        )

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
        self.visible_transactions = list(transactions)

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

            reversed_at = transaction.get("reversed_at")
            reversal_reason = transaction.get("reversal_reason")

            if reversed_at:
                status_text = "İade Edildi"
                description_text = (
                    f"{description} | {created_at} | "
                    f"İade gerekçesi: {reversal_reason or '-'}"
                )
            else:
                status_text = "Aktif"
                description_text = f"{description} | {created_at}"

            values = [
                transaction.get("id", ""),
                student_name,
                transaction.get("account_id", ""),
                type_text,
                self.format_currency(amount),
                status_text,
                description_text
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

        self.update_refund_button()

    def update_refund_button(self):
        selected_rows = self.table.selectionModel().selectedRows()

        if not selected_rows:
            self.refund_button.setEnabled(False)
            return

        row = selected_rows[0].row()

        if row >= len(self.visible_transactions):
            self.refund_button.setEnabled(False)
            return

        transaction = self.visible_transactions[row]

        role = str(self.api.role or "").upper()
        transaction_type = transaction.get("transaction_type")
        already_reversed = transaction.get("reversed_at") is not None

        can_refund_type = (
            transaction_type == "PURCHASE"
            or (
                role == "ADMIN"
                and transaction_type == "DEPOSIT"
            )
        )

        self.refund_button.setEnabled(
            role in ["ADMIN", "CANTEEN_STAFF"]
            and can_refund_type
            and not already_reversed
        )

    def refund_selected_transaction(self):
        selected_rows = self.table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Lütfen iade edilecek işlemi seçin."
            )
            return

        row = selected_rows[0].row()

        if row >= len(self.visible_transactions):
            return

        transaction = self.visible_transactions[row]

        if transaction.get("reversed_at") is not None:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Bu işlem daha önce iade edilmiş."
            )
            return

        transaction_id = transaction.get("id")
        transaction_type = transaction.get("transaction_type")
        amount = self.format_currency(transaction.get("amount", 0))

        role = str(self.api.role or "").upper()

        if role == "CANTEEN_STAFF" and transaction_type != "PURCHASE":
            QMessageBox.warning(
                self,
                "Yetki Hatası",
                "Kantin personeli yalnızca alışveriş işlemlerini iade edebilir."
            )
            return

        reason, accepted = QInputDialog.getText(
            self,
            "İade Gerekçesi",
            "Bu işlemi neden iade ediyorsunuz?"
        )

        if not accepted:
            return

        reason = reason.strip()

        if len(reason) < 3:
            QMessageBox.warning(
                self,
                "Geçersiz Gerekçe",
                "İade gerekçesi en az 3 karakter olmalıdır."
            )
            return

        confirmation = QMessageBox.question(
            self,
            "İade Onayı",
            (
                f"İşlem No: {transaction_id}\n"
                f"İşlem Tutarı: {amount}\n\n"
                "Bu işlemi iade etmek istediğinize emin misiniz?"
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        self.refund_button.setEnabled(False)

        result = self.api.reverse_transaction(
            transaction_id,
            reason
        )

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "İade Başarısız",
                str(result.get(
                    "message",
                    "İade işlemi gerçekleştirilemedi."
                ))
            )
            self.update_refund_button()
            return

        data = result.get("data", {})
        new_balance = data.get("new_balance", 0)

        QMessageBox.information(
            self,
            "İşlem Başarılı",
            (
                "İşlem başarıyla iade edildi.\n\n"
                f"İade Tutarı: {amount}\n"
                f"Yeni Bakiye: {self.format_currency(new_balance)}"
            )
        )

        self.load_transactions()
