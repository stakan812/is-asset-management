import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox,
)
from database.db_manager import DBManager


class MedCenterApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ИС Медицинский центр (БД SQLite + DAL) | ККОТИП")
        self.resize(1000, 600)

        try:
            self.db = DBManager()
        except Exception as e:
            QMessageBox.critical(self, "Критический сбой БД",
                                 f"Не удалось инициализировать базу данных:\n{e}")
            sys.exit(1)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # Панель инструментов
        top_panel = QHBoxLayout()
        self.btn_refresh = QPushButton("Обновить из базы")
        self.btn_refresh.clicked.connect(self.load_data)
        top_panel.addWidget(self.btn_refresh)
        top_panel.addStretch()
        layout.addLayout(top_panel)

        # Таблица
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels([
            "Врач", "Специальность", "Кабинет",
            "Дата и время", "Пациент", "Статус", "ID"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        self.load_data()

    def load_data(self):
        try:
            records = self.db.fetch_all_appointments()
            self.table.setRowCount(0)
            for row_idx, r in enumerate(records):
                self.table.insertRow(row_idx)
                self.table.setItem(row_idx, 0, QTableWidgetItem(r["doctor_name"]))
                self.table.setItem(row_idx, 1, QTableWidgetItem(r["spec_name"]))
                self.table.setItem(row_idx, 2, QTableWidgetItem(r["room_number"]))
                self.table.setItem(row_idx, 3, QTableWidgetItem(r["appointment_time"]))
                self.table.setItem(row_idx, 4, QTableWidgetItem(r["patient_name"]))
                self.table.setItem(row_idx, 5, QTableWidgetItem(r["status"]))
                self.table.setItem(row_idx, 6, QTableWidgetItem(str(r["id"])))

            self.statusBar().showMessage(
                f"Данные успешно загружены из БД. Всего записей: {len(records)}"
            )
        except Exception as e:
            QMessageBox.critical(self, "Ошибка выполнения запроса",
                                 f"Сбой при считывании данных:\n{e}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = MedCenterApp()
    w.show()
    sys.exit(app.exec())