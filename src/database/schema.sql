PRAGMA foreign_keys = ON;

-- Справочник специальностей
CREATE TABLE IF NOT EXISTS specializations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    spec_name VARCHAR(100) NOT NULL UNIQUE
);

-- Справочник кабинетов
CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number VARCHAR(20) NOT NULL UNIQUE,
    floor INTEGER NOT NULL
);

-- Основная таблица: Расписание приемов
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_name VARCHAR(150) NOT NULL,
    spec_id INTEGER NOT NULL REFERENCES specializations(id) ON DELETE RESTRICT,
    room_id INTEGER NOT NULL REFERENCES rooms(id) ON DELETE RESTRICT,
    appointment_time DATETIME NOT NULL,
    patient_name VARCHAR(150) NOT NULL,
    status VARCHAR(30) NOT NULL DEFAULT 'Запланирован'
);