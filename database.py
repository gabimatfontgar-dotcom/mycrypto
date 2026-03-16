import sqlite3

DATABASE = "movimientos.db"


def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def create_table():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS movimientos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            time TEXT,
            moneda_from TEXT,
            cantidad_from REAL,
            moneda_to TEXT,
            cantidad_to REAL
        )
    """)

    conn.commit()
    conn.close()


def insert_movimiento(date, time, moneda_from, cantidad_from, moneda_to, cantidad_to):
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO movimientos
        (date, time, moneda_from, cantidad_from, moneda_to, cantidad_to)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (date, time, moneda_from, cantidad_from, moneda_to, cantidad_to))

    conn.commit()
    conn.close()


def get_movimientos():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM movimientos ORDER BY id DESC")
    movimientos = cursor.fetchall()

    conn.close()
    return movimientos