
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QFrame, QMessageBox,
    QDateEdit, QSpinBox, QComboBox, QScrollArea
)
from PySide6.QtCore import Qt, QDate


class ReportManagement(QWidget):

    def __init__(self, api_client):
        super().__init__()

        self.api = api_client

        self.setWindowTitle("Kantin Otomasyonu - Raporlar")
        self.resize(1150, 800)
        self.setMinimumSize(850, 600)

        self.setup_ui()
        self.load_summary()

    def setup_ui(self):

        # ANA KAYDIRILABILIR ALAN
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self.scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)

        self.content = QWidget()
        layout = QVBoxLayout(self.content)
        layout.setContentsMargins(30, 25, 30, 30)
        layout.setSpacing(20)

        # BASLIK
        title = QLabel("Raporlar")
        title.setStyleSheet("""
            color: #172B4D;
            font-size: 27px;
            font-weight: bold;
        """)
        layout.addWidget(title)

        subtitle = QLabel(
            "Kantin otomasyon sisteminin finansal durumunu inceleyin."
        )
        subtitle.setStyleSheet("""
            color: #718096;
            font-size: 13px;
        """)
        layout.addWidget(subtitle)

        # GENEL FINANSAL DURUM
        summary_title = QLabel("Genel Finansal Durum")
        summary_title.setStyleSheet("""
            color: #172B4D;
            font-size: 20px;
            font-weight: bold;
        """)
        layout.addWidget(summary_title)

        cards_layout = QGridLayout()
        cards_layout.setSpacing(15)

        self.summary_values = {}

        cards = [
            ("total_deposit", "TOPLAM YÜKLENEN", "₺ 0,00"),
            ("total_purchase", "TOPLAM HARCANAN", "₺ 0,00"),
            ("total_balance", "TOPLAM BAKİYE", "₺ 0,00"),
            ("total_students", "TOPLAM ÖĞRENCİ", "0"),
            ("total_cards", "KAYITLI KART", "0")
        ]

        for index, (key, name, value) in enumerate(cards):

            card = QFrame()
            card.setMinimumHeight(115)
            card.setStyleSheet("""
                QFrame {
                    background-color: #FFFFFF;
                    border: 1px solid #E2E8F0;
                    border-radius: 10px;
                }
            """)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(20, 16, 20, 16)
            card_layout.setSpacing(12)

            name_label = QLabel(name)
            name_label.setStyleSheet("""
                color: #718096;
                font-size: 12px;
                font-weight: bold;
                background: transparent;
                border: none;
            """)

            value_label = QLabel(value)
            value_label.setStyleSheet("""
                color: #172B4D;
                font-size: 25px;
                font-weight: bold;
                background: transparent;
                border: none;
            """)

            card_layout.addWidget(name_label)
            card_layout.addWidget(value_label)
            card_layout.addStretch()

            self.summary_values[key] = value_label

            if index < 4:
                cards_layout.addWidget(
                    card, index // 2, index % 2
                )
            else:
                cards_layout.addWidget(card, 2, 0, 1, 2)

        layout.addLayout(cards_layout)

        # GENEL RAPOR YENILE
        self.refresh_button = QPushButton(
            "Genel Raporu Yenile"
        )
        self.refresh_button.setMinimumHeight(40)
        self.refresh_button.clicked.connect(self.load_summary)
        layout.addWidget(self.refresh_button)

        # GUNLUK RAPOR
        daily_title = QLabel("Günlük Rapor")
        daily_title.setStyleSheet("""
            color: #172B4D;
            font-size: 20px;
            font-weight: bold;
        """)
        layout.addWidget(daily_title)

        daily_layout = QHBoxLayout()

        self.daily_date = QDateEdit()
        self.daily_date.setCalendarPopup(True)
        self.daily_date.setDate(QDate.currentDate())
        self.daily_date.setDisplayFormat("dd.MM.yyyy")

        self.daily_button = QPushButton(
            "Günlük Raporu Getir"
        )
        self.daily_button.setMinimumHeight(38)
        self.daily_button.clicked.connect(
            self.load_daily_report
        )

        daily_layout.addWidget(QLabel("Tarih:"))
        daily_layout.addWidget(self.daily_date)
        daily_layout.addWidget(self.daily_button)
        daily_layout.addStretch()

        layout.addLayout(daily_layout)

        self.daily_result = QLabel(
            "Günlük rapor görüntülemek için tarih seçin."
        )
        self.daily_result.setWordWrap(True)
        self.daily_result.setMinimumHeight(150)
        self.daily_result.setAlignment(
            Qt.AlignmentFlag.AlignTop |
            Qt.AlignmentFlag.AlignLeft
        )
        self.daily_result.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.daily_result.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 9px;
                padding: 18px;
                color: #334155;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.daily_result)

        # AYLIK RAPOR
        monthly_title = QLabel("Aylık Rapor")
        monthly_title.setStyleSheet("""
            color: #172B4D;
            font-size: 20px;
            font-weight: bold;
        """)
        layout.addWidget(monthly_title)

        monthly_layout = QHBoxLayout()

        self.month_combo = QComboBox()
        self.month_combo.addItems([
            "Ocak", "Şubat", "Mart", "Nisan",
            "Mayıs", "Haziran", "Temmuz", "Ağustos",
            "Eylül", "Ekim", "Kasım", "Aralık"
        ])
        self.month_combo.setCurrentIndex(
            QDate.currentDate().month() - 1
        )

        self.year_spin = QSpinBox()
        self.year_spin.setRange(2000, 2100)
        self.year_spin.setValue(
            QDate.currentDate().year()
        )

        self.monthly_button = QPushButton(
            "Aylık Raporu Getir"
        )
        self.monthly_button.setMinimumHeight(38)
        self.monthly_button.clicked.connect(
            self.load_monthly_report
        )

        monthly_layout.addWidget(QLabel("Ay:"))
        monthly_layout.addWidget(self.month_combo)
        monthly_layout.addWidget(QLabel("Yıl:"))
        monthly_layout.addWidget(self.year_spin)
        monthly_layout.addWidget(self.monthly_button)
        monthly_layout.addStretch()

        layout.addLayout(monthly_layout)

        self.monthly_result = QLabel(
            "Aylık rapor görüntülemek için ay ve yıl seçin."
        )
        self.monthly_result.setWordWrap(True)
        self.monthly_result.setMinimumHeight(150)
        self.monthly_result.setAlignment(
            Qt.AlignmentFlag.AlignTop |
            Qt.AlignmentFlag.AlignLeft
        )
        self.monthly_result.setTextInteractionFlags(
            Qt.TextInteractionFlag.TextSelectableByMouse
        )
        self.monthly_result.setStyleSheet("""
            QLabel {
                background-color: white;
                border: 1px solid #E2E8F0;
                border-radius: 9px;
                padding: 18px;
                color: #334155;
                font-size: 14px;
            }
        """)
        layout.addWidget(self.monthly_result)

        layout.addStretch()

        # SCROLL ALANINA EKLE
        self.scroll.setWidget(self.content)
        main_layout.addWidget(self.scroll)

        # GENEL TASARIM
        self.setStyleSheet("""
            QWidget {
                background-color: #F4F7FB;
                font-family: Segoe UI;
            }

            QPushButton {
                background-color: #2563EB;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 9px 17px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1D4ED8;
            }

            QDateEdit, QSpinBox, QComboBox {
                background-color: white;
                border: 1px solid #CBD5E1;
                border-radius: 5px;
                padding: 8px;
                min-height: 22px;
                color: #172B4D;
            }

            QScrollArea {
                border: none;
                background-color: #F4F7FB;
            }
        """)

    # PARA FORMATLAMA
    def format_money(self, amount):
        return f"₺ {float(amount or 0):,.2f}"

    # GENEL RAPOR
    def load_summary(self):

        result = self.api.get_summary_report()

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Rapor Hatası",
                result.get(
                    "message",
                    "Genel rapor alınamadı."
                )
            )
            return

        data = result.get("data", {})

        self.summary_values["total_deposit"].setText(
            self.format_money(data.get("total_deposit"))
        )

        self.summary_values["total_purchase"].setText(
            self.format_money(data.get("total_purchase"))
        )

        self.summary_values["total_balance"].setText(
            self.format_money(data.get("total_balance"))
        )

        self.summary_values["total_students"].setText(
            str(data.get("total_students", 0))
        )

        self.summary_values["total_cards"].setText(
            str(data.get("total_cards", 0))
        )

    def load_daily_report(self):

        selected_date = self.daily_date.date().toString(
            "yyyy-MM-dd"
        )

        result = self.api.get_daily_report(selected_date)

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Günlük Rapor Hatası",
                result.get("message", "Günlük rapor alınamadı.")
            )
            return

        data = result.get("data", {})

        self.daily_result.setText(
            f"Tarih: {data.get('report_date', selected_date)}\n\n"
            f"Para Yükleme Sayısı: {data.get('deposit_count', 0)}\n"
            f"Toplam Yüklenen Para: "
            f"{self.format_money(data.get('deposit_total'))}"
        )

    def load_monthly_report(self):

        year = self.year_spin.value()
        month = self.month_combo.currentIndex() + 1

        result = self.api.get_monthly_report(year, month)

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Aylık Rapor Hatası",
                result.get("message", "Aylık rapor alınamadı.")
            )
            return

        data = result.get("data", {})

        self.monthly_result.setText(
            f"Dönem: {self.month_combo.currentText()} {year}\n\n"
            f"Para Yükleme Sayısı: {data.get('deposit_count', 0)}\n"
            f"Toplam Yüklenen Para: "
            f"{self.format_money(data.get('deposit_total'))}"
        )
