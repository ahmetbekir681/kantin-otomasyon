
from PySide6.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame,
    QTableWidget, QTableWidgetItem, QMessageBox,
    QHeaderView, QDialog, QFormLayout
)
from PySide6.QtCore import Qt


class AddStudentDialog(QDialog):
    def __init__(self, api):
        super().__init__()

        self.api = api

        self.setWindowTitle("Yeni Öğrenci Ekle")
        self.setFixedSize(400, 300)

        layout = QVBoxLayout()
        form = QFormLayout()

        self.first_name = QLineEdit()
        self.last_name = QLineEdit()
        self.classroom = QLineEdit()

        self.first_name.setPlaceholderText("Öğrenci adı")
        self.last_name.setPlaceholderText("Öğrenci soyadı")
        self.classroom.setPlaceholderText("Örn. 5-A")

        form.addRow("Ad:", self.first_name)
        form.addRow("Soyad:", self.last_name)
        form.addRow("Sınıf:", self.classroom)

        layout.addLayout(form)

        save_button = QPushButton("ÖĞRENCİYİ KAYDET")
        save_button.clicked.connect(self.save_student)

        layout.addWidget(save_button)

        self.setLayout(layout)

    def save_student(self):
        first_name = self.first_name.text().strip()
        last_name = self.last_name.text().strip()
        classroom = self.classroom.text().strip()

        if not first_name or not last_name or not classroom:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Tüm alanları doldurun."
            )
            return

        result = self.api.create_student(
            first_name,
            last_name,
            classroom
        )

        if result["success"]:
            QMessageBox.information(
                self,
                "Başarılı",
                "Öğrenci başarıyla eklendi."
            )
            self.accept()
        else:
            QMessageBox.warning(
                self,
                "Hata",
                result["message"]
            )


class StudentManagement(QWidget):
    def __init__(self, api_client):
        super().__init__()

        self.api = api_client
        self.students = []
        self.visible_students = []

        self.setWindowTitle("Öğrenci Yönetimi")
        self.resize(1000, 700)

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

            QLineEdit {
                background-color: white;
                border: 1px solid #DCE3EC;
                border-radius: 8px;
                padding: 10px;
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

            QPushButton:disabled {
                background-color: #94A3B8;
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
        """)

        self.create_ui()
        self.load_students()

    def create_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(18)

        title = QLabel("Öğrenci Yönetimi")
        title.setObjectName("title")

        subtitle = QLabel(
            "Öğrencileri görüntüleyin, yeni öğrenci kaydedin veya silin."
        )

        layout.addWidget(title)
        layout.addWidget(subtitle)

        # ARAMA VE BUTONLAR
        top_layout = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Öğrenci ara...")
        self.search_input.textChanged.connect(
            self.filter_students
        )

        add_button = QPushButton("+ Yeni Öğrenci")
        add_button.clicked.connect(
            self.open_add_dialog
        )

        refresh_button = QPushButton("Yenile")
        refresh_button.clicked.connect(
            self.load_students
        )

        self.delete_button = QPushButton("Öğrenciyi Sil")
        self.delete_button.setEnabled(False)
        self.delete_button.setStyleSheet("""
            QPushButton {
                background-color: #DC2626;
                color: white;
            }

            QPushButton:hover {
                background-color: #B91C1C;
            }

            QPushButton:disabled {
                background-color: #94A3B8;
            }
        """)
        self.delete_button.clicked.connect(
            self.delete_selected_student
        )

        top_layout.addWidget(self.search_input)
        top_layout.addWidget(add_button)
        top_layout.addWidget(self.delete_button)
        top_layout.addWidget(refresh_button)

        layout.addLayout(top_layout)

        # ÖĞRENCİ TABLOSU
        card = QFrame()
        card.setObjectName("card")

        card_layout = QVBoxLayout()
        card_layout.setContentsMargins(15, 15, 15, 15)

        self.table = QTableWidget()
        self.table.setColumnCount(4)

        self.table.setHorizontalHeaderLabels([
            "ID",
            "Ad",
            "Soyad",
            "Sınıf"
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
            self.update_delete_button
        )

        card_layout.addWidget(self.table)
        card.setLayout(card_layout)

        layout.addWidget(card)

        self.setLayout(layout)

    # ÖĞRENCİLERİ GETİR
    def load_students(self):
        result = self.api.get_students()

        if not result["success"]:
            QMessageBox.warning(
                self,
                "Hata",
                result["message"]
            )
            return

        self.students = result["data"]
        self.filter_students()

    # TABLOYU DOLDUR
    def display_students(self, students):
        self.table.setRowCount(0)
        self.visible_students = list(students)

        for row, student in enumerate(students):
            self.table.insertRow(row)

            values = [
                student.get("id", ""),
                student.get("first_name", ""),
                student.get("last_name", ""),
                student.get("classroom", "")
            ]

            for column, value in enumerate(values):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                self.table.setItem(
                    row,
                    column,
                    item
                )

        self.update_delete_button()

    # ÖĞRENCİ ARA
    def filter_students(self):
        search = self.search_input.text().strip().casefold()

        filtered = [
            student for student in self.students
            if search in (
                str(student.get("first_name", "")) + " " +
                str(student.get("last_name", ""))
            ).casefold()
        ]

        self.display_students(filtered)

    # SIL BUTONUNU KONTROL ET
    def update_delete_button(self):
        selected_rows = self.table.selectionModel().selectedRows()

        self.delete_button.setEnabled(
            len(selected_rows) > 0
        )

    # SECILEN OGRENCIYI SIL
    def delete_selected_student(self):
        selected_rows = self.table.selectionModel().selectedRows()

        if not selected_rows:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Lütfen silmek istediğiniz öğrenciyi seçin."
            )
            return

        row = selected_rows[0].row()

        if row >= len(self.visible_students):
            return

        student = self.visible_students[row]

        student_id = student.get("id")
        first_name = student.get("first_name", "")
        last_name = student.get("last_name", "")
        classroom = student.get("classroom", "")

        confirmation = QMessageBox.question(
            self,
            "Öğrenci Silme Onayı",
            (
                f"{first_name} {last_name} ({classroom}) "
                "öğrencisini silmek istediğinize emin misiniz?\n\n"
                "Öğrencinin hesabı ve işlem geçmişi de silinecek. "
                "Bağlı RFID kartı ise korunarak boşa çıkarılacak.\n\n"
                "Bu işlem geri alınamaz."
            ),
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        self.delete_button.setEnabled(False)

        result = self.api.delete_student(student_id)

        if not result.get("success"):
            QMessageBox.warning(
                self,
                "Silme Başarısız",
                str(result.get(
                    "message",
                    "Öğrenci silinemedi."
                ))
            )
            self.update_delete_button()
            return

        QMessageBox.information(
            self,
            "Başarılı",
            (
                f"{first_name} {last_name} başarıyla silindi.\n\n"
                "RFID kartı sistemde korunarak boşa çıkarıldı. "
                "Başka bir öğrenciye atanabilir."
            )
        )

        self.load_students()

    # YENİ ÖĞRENCİ EKLEME PENCERESİ
    def open_add_dialog(self):
        dialog = AddStudentDialog(self.api)

        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_students()
