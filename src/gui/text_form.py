import sys
import re
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QLabel, QLineEdit, QTextEdit, QPushButton,
                             QMessageBox)
from PyQt6.QtCore import QRegularExpression
from PyQt6.QtGui import QRegularExpressionValidator


# Список запрещенных стоп-слов (Вариант 3)
STOP_WORDS = ["мат", "спам", "реклама", "оскорбление", "казино"]


class TextAppWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ЛПЗ №2: Текстовые компоненты ИС (Вариант 3)")
        self.resize(750, 500)

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # 1. Заголовок
        lbl_title = QLabel("Регистрация путевого листа / карточки авто")
        lbl_title.setStyleSheet("font-size: 16px; font-weight: bold;")
        main_layout.addWidget(lbl_title)

        # 2. Госномер служебного авто (маска по регулярному выражению)
        main_layout.addWidget(QLabel("Госномер служебного авто (Формат: А123БВ):"))
        self.txt_code = QLineEdit()
        self.txt_code.setPlaceholderText("Например: А123БВ")
        regex = QRegularExpression(r"^[А-Я]{1}[0-9]{3}[А-Я]{2}$")
        self.txt_code.setValidator(QRegularExpressionValidator(regex))
        main_layout.addWidget(self.txt_code)

        # 3. Поле ввода пароля (оставим как в базовой форме)
        main_layout.addWidget(QLabel("Пароль доступа:"))
        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_pass.setPlaceholderText("Введите пароль не менее 8 символов")
        main_layout.addWidget(self.txt_pass)

        # 4. Многострочное поле (примечание)
        main_layout.addWidget(QLabel("Примечание / Описание:"))
        self.txt_notes = QTextEdit()
        self.txt_notes.setPlaceholderText("Введите текст. Стоп-слова будут подсвечены при обработке.")
        self.txt_notes.textChanged.connect(self.update_stats)
        main_layout.addWidget(self.txt_notes)

        # 5. Метка статистики
        self.lbl_stats = QLabel("Символов: 0 | Слов: 0 | Строк: 0 | Стоп-слов: 0")
        self.lbl_stats.setStyleSheet("color: #777777; font-style: italic;")
        main_layout.addWidget(self.lbl_stats)

        # 6. Кнопки
        btn_layout = QHBoxLayout()
        self.btn_process = QPushButton("Сохранить и обработать")
        self.btn_clear = QPushButton("Очистить поля")
        self.btn_clean_words = QPushButton("Удалить стоп-слова")

        self.btn_process.setStyleSheet("background-color: #2563eb; color: white; padding: 8px; font-weight: bold;")
        self.btn_clear.setStyleSheet("background-color: #e2e8f0; color: #1e293b; padding: 8px;")
        self.btn_clean_words.setStyleSheet("background-color: #f59e0b; color: white; padding: 8px;")

        btn_layout.addWidget(self.btn_process)
        btn_layout.addWidget(self.btn_clean_words)
        btn_layout.addWidget(self.btn_clear)
        main_layout.addLayout(btn_layout)

        self.btn_process.clicked.connect(self.on_process)
        self.btn_clean_words.clicked.connect(self.on_clean_stop_words)
        self.btn_clear.clicked.connect(self.on_clear)

    def _count_stop_words(self, text):
        """Считает количество вхождений стоп-слов (регистронезависимо)."""
        text_lower = text.lower()
        return sum(text_lower.count(w) for w in STOP_WORDS)

    def update_stats(self):
        text = self.txt_notes.toPlainText()
        char_count = len(text)
        word_count = len(text.split())
        line_count = len(text.splitlines())
        stop_count = self._count_stop_words(text)
        self.lbl_stats.setText(
            f"Символов: {char_count} | Слов: {word_count} | "
            f"Строк: {line_count} | Стоп-слов: {stop_count}"
        )

    def on_clean_stop_words(self):
        """Удаляет стоп-слова из примечания (регистронезависимо)."""
        text = self.txt_notes.toPlainText()
        cleaned = text
        for word in STOP_WORDS:
            # \b — граница слова, чтобы не удалять куски других слов
            cleaned = re.sub(rf"\b{re.escape(word)}\b", "", cleaned, flags=re.IGNORECASE)
        # убираем двойные пробелы после удаления
        cleaned = re.sub(r"[ \t]{2,}", " ", cleaned).strip()
        self.txt_notes.setPlainText(cleaned)
        QMessageBox.information(self, "Готово",
                                "Стоп-слова удалены из примечания.")

    def on_clear(self):
        self.txt_code.clear()
        self.txt_pass.clear()
        self.txt_notes.clear()
        self.update_stats()

    def on_process(self):
        code = self.txt_code.text()
        password = self.txt_pass.text()
        notes = self.txt_notes.toPlainText().strip()

        if not self.txt_code.hasAcceptableInput():
            QMessageBox.warning(self, "Ошибка валидации",
                                "Госномер не соответствует формату 'А123БВ'!")
            return
        if len(password) < 8:
            QMessageBox.warning(self, "Ошибка валидации",
                                "Пароль должен содержать не менее 8 символов!")
            return
        if not notes:
            QMessageBox.warning(self, "Ошибка валидации",
                                "Заполните примечание!")
            return
        if self._count_stop_words(notes) > 0:
            QMessageBox.warning(self, "Обнаружены стоп-слова",
                                "Удалите запрещенные слова перед сохранением "
                                "(кнопка «Удалить стоп-слова»).")
            return

        QMessageBox.information(self, "Успех",
                                f"Карточка авто {code} успешно принята в обработку!")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TextAppWindow()
    window.show()
    sys.exit(app.exec())
