import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QLabel, QTextEdit, QToolBar, QStatusBar, QMessageBox)
from PyQt6.QtGui import QAction, QKeySequence, QActionGroup
from PyQt6.QtCore import Qt


class MenuSystemWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ЛПЗ №4: Навигация и меню ИС ККОТиП")
        self.resize(850, 550)

        # Центральный виджет - рабочий журнал операций
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.addWidget(QLabel("Журнал команд оператора информационной системы:"))

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        layout.addWidget(self.log_area)

        # Инициализация строки состояния
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.status.showMessage("Система готова. Ожидание команды пользователя...")

        # Построение меню и тулбара
        self.create_actions()
        self.create_menus()
        self.create_toolbars()

    def create_actions(self):
        # 1. Действие 'Новая запись'
        self.act_new = QAction("&Новая запись", self)
        self.act_new.setShortcut(QKeySequence("Ctrl+N"))
        self.act_new.setStatusTip("Создать новую запись в журнале учета")
        self.act_new.triggered.connect(lambda: self.log_action("Вызвана команда: [Создать запись]"))

        # 2. Действие 'Сохранить'
        self.act_save = QAction("&Сохранить", self)
        self.act_save.setShortcut(QKeySequence("Ctrl+S"))
        self.act_save.setStatusTip("Зафиксировать изменения в базе данных")
        self.act_save.triggered.connect(lambda: self.log_action("Вызвана команда: [Сохранить в БД]"))

        # 3. Действие 'Очистить журнал'
        self.act_clear = QAction("&Очистить журнал", self)
        self.act_clear.setShortcut(QKeySequence("Ctrl+L"))
        self.act_clear.setStatusTip("Очистить поле журнала команд")
        self.act_clear.triggered.connect(self.log_area.clear)

        # 4. Двухпозиционное действие 'Режим только для чтения'
        self.act_readonly = QAction("Заблокировать интерфейс", self)
        self.act_readonly.setCheckable(True)
        self.act_readonly.triggered.connect(self.toggle_mode)

        # 5. Выход
        self.act_exit = QAction("&Выход из системы", self)
        self.act_exit.setShortcut(QKeySequence("Ctrl+Q"))
        self.act_exit.triggered.connect(self.close)

    def create_menus(self):
        menu_bar = self.menuBar()

        # Меню 'Файл'
        file_menu = menu_bar.addMenu("&Файл")
        file_menu.addAction(self.act_new)
        file_menu.addAction(self.act_save)
        file_menu.addSeparator()

        # Вложенное подменю 'Экспорт'
        export_sub = file_menu.addMenu("Экспорт отчета...")
        act_exp_excel = QAction("В формат MS Excel (.xlsx)", self)
        act_exp_excel.triggered.connect(lambda: self.log_action("Экспорт в Excel завершен"))
        act_exp_pdf = QAction("В формат PDF (.pdf)", self)
        act_exp_pdf.triggered.connect(lambda: self.log_action("Экспорт в PDF завершен"))
        export_sub.addAction(act_exp_excel)
        export_sub.addAction(act_exp_pdf)

        file_menu.addSeparator()
        file_menu.addAction(self.act_exit)

        # Меню 'Правка'
        edit_menu = menu_bar.addMenu("&Правка")
        edit_menu.addAction(self.act_clear)
        edit_menu.addAction(self.act_readonly)

        # --- НОВОЕ МЕНЮ ДЛЯ ВАРИАНТА 5 ---
        net_menu = menu_bar.addMenu("&Сетевой мониторинг")

        # Добавляем обычные команды
        act_scan = QAction("Сканирование узлов", self)
        act_scan.triggered.connect(lambda: self.log_action("Запущено сканирование узлов..."))
        net_menu.addAction(act_scan)

        act_ping = QAction("Пинг", self)
        act_ping.triggered.connect(lambda: self.log_action("Выполняется пинг..."))
        net_menu.addAction(act_ping)

        act_trace = QAction("Трассировка", self)
        act_trace.triggered.connect(lambda: self.log_action("Запущена трассировка..."))
        net_menu.addAction(act_trace)

        net_menu.addSeparator()

        # Создаем подменю для выбора протокола
        protocol_sub = net_menu.addMenu("Выбор протокола")

        # Создаем группу действий (чтобы выбрать можно было только один протокол)
        self.protocol_group = QActionGroup(self)
        self.protocol_group.setExclusive(True)  # Включаем режим "только один"

        # Создаем действия для протоколов
        act_icmp = QAction("ICMP", self, checkable=True)
        act_icmp.triggered.connect(lambda: self.log_action("Выбран протокол: ICMP"))

        act_tcp = QAction("TCP", self, checkable=True)
        act_tcp.triggered.connect(lambda: self.log_action("Выбран протокол: TCP"))

        act_udp = QAction("UDP", self, checkable=True)
        act_udp.triggered.connect(lambda: self.log_action("Выбран протокол: UDP"))

        # Добавляем их в группу и в подменю
        self.protocol_group.addAction(act_icmp)
        self.protocol_group.addAction(act_tcp)
        self.protocol_group.addAction(act_udp)

        protocol_sub.addAction(act_icmp)
        protocol_sub.addAction(act_tcp)
        protocol_sub.addAction(act_udp)

        # По умолчанию выбираем ICMP
        act_icmp.setChecked(True)
        # ---------------------------------

        # Меню 'Справка'
        help_menu = menu_bar.addMenu("&Справка")
        act_about = QAction("&О системе...", self)
        act_about.triggered.connect(self.show_about)
        help_menu.addAction(act_about)

    def create_toolbars(self):
        toolbar = QToolBar("Панель быстрого доступа")
        toolbar.setMovable(True)
        self.addToolBar(toolbar)
        toolbar.addAction(self.act_new)
        toolbar.addAction(self.act_save)
        toolbar.addSeparator()
        toolbar.addAction(self.act_clear)

    def log_action(self, message):
        self.log_area.append(message)
        self.status.showMessage(f"Статус: {message}", 4000)

    def toggle_mode(self, checked):
        state = "ВКЛЮЧЕН" if checked else "ОТКЛЮЧЕН"
        self.act_new.setEnabled(not checked)
        self.act_save.setEnabled(not checked)
        self.log_action(f"Режим блокировки: {state}")

    def show_about(self):
        QMessageBox.information(self, "О системе", "Информационная система ККОТиП\nВерсия 1.0 (PyQt6 Architecture)")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = MenuSystemWindow()
    win.show()
    sys.exit(app.exec())