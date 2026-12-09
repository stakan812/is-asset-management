import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QDialog, QWidget,
    QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QMessageBox
)
from PyQt6.QtCore import pyqtSignal, Qt


# ================ 1. МОДАЛЬНОЕ ДИАЛОГОВОЕ ОКНО ================
class ItemEditDialog(QDialog):
    # Сигнал передает словарь с валидированными данными объекта
    data_submitted = pyqtSignal(dict)

    def __init__(self, parent=None, item_data=None):
        super().__init__(parent)
        self.setWindowTitle("Карточка объекта учета")
        self.setFixedSize(450, 320)
        self.setModal(True)  # Модальный режим

        self.is_edit_mode = item_data is not None
        layout = QVBoxLayout(self)

        # Поле 1: Инвентарный номер
        layout.addWidget(QLabel("Инвентарный номер / Код:"))
        self.txt_code = QLineEdit(self)
        self.txt_code.setPlaceholderText("Например: INV-2026-001")
        layout.addWidget(self.txt_code)

        # Поле 2: Наименование
        layout.addWidget(QLabel("Наименование оборудования / сотрудника:"))
        self.txt_name = QLineEdit(self)
        self.txt_name.setPlaceholderText("Введите полное наименование...")
        layout.addWidget(self.txt_name)

        # Поле 3: Категория
        layout.addWidget(QLabel("Категория учета:"))
        self.combo_cat = QComboBox(self)
        self.combo_cat.addItems([
            "Серверное оборудование", "Сетевые коммутаторы",
            "Рабочие станции", "Оргтехника"
        ])
        layout.addWidget(self.combo_cat)

        # Поле 4: Ответственный
        layout.addWidget(QLabel("Ответственное лицо (ФИО):"))
        self.txt_owner = QLineEdit(self)
        self.txt_owner.setPlaceholderText("ФИО сотрудника...")
        layout.addWidget(self.txt_owner)

        # Кнопки диалога
        btn_box = QHBoxLayout()
        self.btn_save = QPushButton("Сохранить", self)
        self.btn_cancel = QPushButton("Отмена", self)

        self.btn_save.setStyleSheet("background-color: #2563eb; color: white; font-weight: bold; padding: 6px;")
        self.btn_save.clicked.connect(self.on_save)
        self.btn_cancel.clicked.connect(self.reject)

        btn_box.addWidget(self.btn_save)
        btn_box.addWidget(self.btn_cancel)
        layout.addLayout(btn_box)

        # Заполнение полей, если открыт режим редактирования
        if self.is_edit_mode:
            self.txt_code.setText(item_data.get("code", ""))
            self.txt_code.setEnabled(False)  # Код менять нельзя
            self.txt_name.setText(item_data.get("name", ""))
            self.combo_cat.setCurrentText(item_data.get("category", ""))
            self.txt_owner.setText(item_data.get("owner", ""))

    def on_save(self):
        code = self.txt_code.text().strip()
        name = self.txt_name.text().strip()
        owner = self.txt_owner.text().strip()

        if not code or not name or not owner:
            QMessageBox.warning(self, "Ошибка ввода", "Все поля карточки обязательны для заполнения!")
            return

        record = {
            "code": code,
            "name": name,
            "category": self.combo_cat.currentText(),
            "owner": owner
        }

        self.data_submitted.emit(record)  # Отправка сигнала в главное окно
        self.accept()


# ================== 2. ГЛАВНОЕ ОКНО РЕЕСТРА ИС ==================
class MultiWindowApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Информационная система ККОТиП - Реестр оборудования")
        self.resize(900, 580)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Панель действий
        action_layout = QHBoxLayout()
        self.btn_add = QPushButton("+ Добавить запись")
        self.btn_edit = QPushButton("+ Редактировать выбранную")
        self.btn_delete = QPushButton("+ Удалить")

        self.btn_add.setStyleSheet("background-color: #16a34a; color: white; font-weight: bold; padding: 6px;")
        self.btn_edit.setStyleSheet("background-color: #3b82f6; color: white; padding: 6px;")
        self.btn_delete.setStyleSheet("background-color: #ef4444; color: white; padding: 6px;")

        self.btn_add.clicked.connect(self.open_add_dialog)
        self.btn_edit.clicked.connect(self.open_edit_dialog)
        self.btn_delete.clicked.connect(self.delete_selected)

        action_layout.addWidget(self.btn_add)
        action_layout.addWidget(self.btn_edit)
        action_layout.addWidget(self.btn_delete)
        action_layout.addStretch()
        main_layout.addLayout(action_layout)

        # Таблица реестра
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Код / Инв. №", "Наименование", "Категория", "Ответственный"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        main_layout.addWidget(self.table)

        # Строка состояния
        self.statusBar().showMessage("Реестр инициализирован. Записей: 0")

    def open_add_dialog(self):
        dialog = ItemEditDialog(self)
        dialog.data_submitted.connect(self.handle_add_record)
        dialog.exec()

    def handle_add_record(self, data):
        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(data["code"]))
        self.table.setItem(row, 1, QTableWidgetItem(data["name"]))
        self.table.setItem(row, 2, QTableWidgetItem(data["category"]))
        self.table.setItem(row, 3, QTableWidgetItem(data["owner"]))
        self.statusBar().showMessage(f"Добавлена запись: {data['code']} | Всего записей: {self.table.rowCount()}")

    def open_edit_dialog(self):
        curr_row = self.table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите строку для редактирования в таблице!")
            return

        current_data = {
            "code": self.table.item(curr_row, 0).text(),
            "name": self.table.item(curr_row, 1).text(),
            "category": self.table.item(curr_row, 2).text(),
            "owner": self.table.item(curr_row, 3).text()
        }

        dialog = ItemEditDialog(self, item_data=current_data)
        dialog.data_submitted.connect(lambda updated_data: self.handle_update_record(curr_row, updated_data))
        dialog.exec()

    def handle_update_record(self, row, data):
        self.table.setItem(row, 1, QTableWidgetItem(data["name"]))
        self.table.setItem(row, 2, QTableWidgetItem(data["category"]))
        self.table.setItem(row, 3, QTableWidgetItem(data["owner"]))
        self.statusBar().showMessage(f"Обновлена запись: {data['code']}")

    def delete_selected(self):
        curr_row = self.table.currentRow()
        if curr_row < 0:
            QMessageBox.warning(self, "Внимание", "Выберите строку для удаления!")
            return

        code = self.table.item(curr_row, 0).text()
        confirm = QMessageBox.question(
            self, "Подтверждение", f"Вы действительно хотите удалить запись {code}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if confirm == QMessageBox.StandardButton.Yes:
            self.table.removeRow(curr_row)
            self.statusBar().showMessage(f"Удалена запись: {code} | Всего записей: {self.table.rowCount()}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MultiWindowApp()
    window.show()
    sys.exit(app.exec())