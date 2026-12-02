import sqlite3

DB_FILE = "database.db"

SQL_SCHEMA = """
-- ===============================
-- USERS TABLE (FINAL ✅)
-- ===============================
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    username TEXT UNIQUE,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'user'
);

-- 🔐 DEFAULT ADMIN ACCOUNT
INSERT OR IGNORE INTO users (first_name, last_name, email, password, role)
VALUES ('Admin', 'User', 'admin@site.com', 'admin@123', 'admin');

-- ===============================
-- PRODUCTS TABLE
-- ===============================
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    cost INTEGER NOT NULL,
    price INTEGER NOT NULL,
    profit INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================
-- EVENTS TABLE (CORE)
-- ===============================
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    date TEXT NOT NULL,
    location TEXT NOT NULL,
    description TEXT,
    skill TEXT,
    registration_start TEXT NOT NULL,
    registration_end TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================
-- EVENT REGISTRATIONS TABLE
-- ===============================
CREATE TABLE IF NOT EXISTS event_registrations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    phone TEXT NOT NULL,

    event_id INTEGER NOT NULL,              -- 🔑 FIXED NAMING
    status TEXT DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (event_id) REFERENCES events(id)
);
-- ===============================
-- EVENT PRODUCTS TABLE (MISSING ❗)
-- ===============================
CREATE TABLE IF NOT EXISTS event_products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL,
    user_email TEXT NOT NULL,
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    price INTEGER NOT NULL,
    image TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (event_id) REFERENCES events(id)
);


-- ===============================
-- FEEDBACK TABLE (UNCHANGED ✅)
-- ===============================
CREATE TABLE IF NOT EXISTS feedback (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    skill TEXT NOT NULL,
    event TEXT NOT NULL,
    items_sold INTEGER NOT NULL,
    price INTEGER NOT NULL,
    total_income INTEGER NOT NULL,
    rating INTEGER CHECK (rating BETWEEN 1 AND 5),
    experience TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================
-- LESSONS TABLE
-- ===============================
CREATE TABLE IF NOT EXISTS lessons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    skill_name TEXT NOT NULL,
    language TEXT NOT NULL,
    intro TEXT NOT NULL,
    video_url TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===============================
-- DOUBTS TABLE
-- ===============================
CREATE TABLE IF NOT EXISTS doubts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user TEXT NOT NULL,
    lesson_id INTEGER NOT NULL,
    question TEXT NOT NULL,
    answer TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
);
"""

conn = sqlite3.connect(DB_FILE)
conn.executescript(SQL_SCHEMA)
conn.close()

print("✅ Database created / upgraded successfully!")