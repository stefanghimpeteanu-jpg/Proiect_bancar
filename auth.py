import sqlite3
from database import DB_NAME

# Am scos hash_password pentru a lucra direct cu PIN-ul de 4 cifre
# (pentru proiecte didactice e ok, in productie s-ar folosi tot hash)

def register(username, pin):
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Inseram user-ul si PIN-ul
        cursor.execute("INSERT INTO users (username, pin) VALUES (?, ?)", (username, pin))
        user_id = cursor.lastrowid
        
        # Ii cream automat si un cont cu sold 0 la inregistrare
        cursor.execute("INSERT INTO conturi (user_id, sold) VALUES (?, 0)", (user_id,))
        
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False

def login(username, pin):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Verificam daca exista user cu acest username si pin
    cursor.execute("SELECT id, username FROM users WHERE username = ? AND pin = ?", (username, pin))
    user = cursor.fetchone()
    
    conn.close()
    return user