import sqlite3
from typing import List, Dict, Any


class DBManager:
    def __init__(self, db_path: str = "med_center.db"):
        self.db_path = db_path
        self.init_database()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def init_database(self):
        """Создание таблиц и начальное наполнение тестовыми справочниками"""
        with self._get_connection() as conn:
            cur = conn.cursor()

            # Создание таблиц
            cur.execute("""
                CREATE TABLE IF NOT EXISTS specializations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    spec_name TEXT NOT NULL UNIQUE
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS rooms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    room_number TEXT NOT NULL UNIQUE,
                    floor INTEGER NOT NULL
                );
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    doctor_name TEXT NOT NULL,
                    spec_id INTEGER NOT NULL REFERENCES specializations(id) ON DELETE RESTRICT,
                    room_id INTEGER NOT NULL REFERENCES rooms(id) ON DELETE RESTRICT,
                    appointment_time TEXT NOT NULL,
                    patient_name TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Запланирован'
                );
            """)

            # Первичное наполнение справочников
            cur.execute("SELECT COUNT(*) FROM specializations;")
            if cur.fetchone()[0] == 0:
                cur.executemany(
                    "INSERT INTO specializations (spec_name) VALUES (?);",
                    [
                        ("Терапевт",),
                        ("Кардиолог",),
                        ("Хирург",),
                    ],
                )
                cur.executemany(
                    "INSERT INTO rooms (room_number, floor) VALUES (?, ?);",
                    [
                        ("101", 1),
                        ("205", 2),
                        ("310", 3),
                    ],
                )
                # Добавление начальных записей в расписание
                cur.executemany(
                    """INSERT INTO appointments 
                       (doctor_name, spec_id, room_id, appointment_time, patient_name, status) 
                       VALUES (?, ?, ?, ?, ?, ?);""",
                    [
                        ("Иванов И.И.", 1, 1, "2026-05-20 09:00", "Петров А.А.", "Запланирован"),
                        ("Смирнова Е.В.", 2, 2, "2026-05-20 10:30", "Сидоров В.В.", "Запланирован"),
                        ("Козлов Д.С.", 3, 3, "2026-05-20 12:00", "Николаев С.С.", "Завершен"),
                        ("Иванов И.И.", 1, 1, "2026-05-21 08:30", "Федорова М.И.", "Запланирован"),
                        ("Смирнова Е.В.", 2, 2, "2026-05-21 14:00", "Кузнецов П.П.", "Отменен"),
                    ],
                )
            conn.commit()

    def fetch_all_appointments(self) -> List[Dict[str, Any]]:
        """Выборка расписания с объединением справочников (JOIN)"""
        query = """
            SELECT a.id, a.doctor_name, s.spec_name, r.room_number, 
                   a.appointment_time, a.patient_name, a.status
            FROM appointments a
            JOIN specializations s ON a.spec_id = s.id
            JOIN rooms r ON a.room_id = r.id
            ORDER BY a.appointment_time ASC;
        """
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(query)
            return [dict(row) for row in cur.fetchall()]

    def insert_appointment(self, doctor: str, spec_id: int, room_id: int,
                           app_time: str, patient: str, status: str):
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                """INSERT INTO appointments 
                   (doctor_name, spec_id, room_id, appointment_time, patient_name, status) 
                   VALUES (?, ?, ?, ?, ?, ?);""",
                (doctor, spec_id, room_id, app_time, patient, status),
            )
            conn.commit()