import sqlite3

DB_NAME = "banca.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # Tabel Useri
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            pin TEXT NOT NULL
        )
    """)

    # Tabel Cont Principal (RON)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conturi (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            sold REAL DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    # --- NOU: Tabel Portofele Valuta ---
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS portofele (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            valuta TEXT NOT NULL,
            sold REAL DEFAULT 0,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    # Tabel Tranzactii
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tranzactii (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sursa_id INTEGER NOT NULL,
            dest_id INTEGER,
            tip TEXT NOT NULL, 
            suma REAL NOT NULL,
            data TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            detalii_extra TEXT, -- Camp nou pentru a salva moneda (ex: "EUR")
            FOREIGN KEY(sursa_id) REFERENCES users(id),
            FOREIGN KEY(dest_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()