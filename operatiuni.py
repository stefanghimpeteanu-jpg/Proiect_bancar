import sqlite3
from database import DB_NAME

# Cursuri valutar hardcodate (pentru simulare)
CURS_VALUTAR = {
    "EUR": 4.97,
    "GBP": 5.85,
    "USD": 4.65,
    "CHF": 5.30
}

# --- FUNCTII AJUTATOARE ---

def get_cont(user_id):
    """Returneaza contul principal in RON. Il creeaza daca nu exista."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT id, sold FROM conturi WHERE user_id = ?", (user_id,))
    cont = cursor.fetchone()

    if not cont:
        cursor.execute("INSERT INTO conturi (user_id, sold) VALUES (?, 0)", (user_id,))
        conn.commit()
        cursor.execute("SELECT id, sold FROM conturi WHERE user_id = ?", (user_id,))
        cont = cursor.fetchone()

    conn.close()
    return cont

def get_portofele(user_id):
    """Returneaza o lista de tupluri (valuta, sold) pentru userul dat."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT valuta, sold FROM portofele WHERE user_id = ?", (user_id,))
    rows = cursor.fetchall()
    conn.close()
    return rows

def adauga_tranzactie(sursa_id, dest_id, tip, suma, detalii_extra=""):
    """Inregistreaza tranzactia in istoric. detalii_extra poate stoca moneda sau alte info."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO tranzactii (sursa_id, dest_id, tip, suma, detalii_extra) 
        VALUES (?, ?, ?, ?, ?)
    """, (sursa_id, dest_id, tip, suma, detalii_extra))
    conn.commit()
    conn.close()

# --- OPERATIUNI PRINCIPALE (RON) ---

def depunere(user_id, suma):
    cont_id, sold = get_cont(user_id)
    sold_nou = sold + suma
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE conturi SET sold = ? WHERE id = ?", (sold_nou, cont_id))
    conn.commit()
    conn.close()
    
    # La depunere consideram implicit RON
    adauga_tranzactie(user_id, None, "Depunere", suma, "RON")

def retragere(user_id, suma):
    cont_id, sold = get_cont(user_id)
    
    if sold < suma:
        return False 
        
    sold_nou = sold - suma
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("UPDATE conturi SET sold = ? WHERE id = ?", (sold_nou, cont_id))
    conn.commit()
    conn.close()
    
    adauga_tranzactie(user_id, None, "Retragere", suma, "RON")
    return True

# --- OPERATIUNI VALUTARE ---

def schimb_valutar(user_id, moneda_destinatie, suma_ron):
    """Cumpara valuta folosind RON din contul principal."""
    if moneda_destinatie not in CURS_VALUTAR:
        return "moneda_invalida"
    
    curs = CURS_VALUTAR[moneda_destinatie]
    suma_valuta = suma_ron / curs
    
    # 1. Verificam sold RON
    cont_id, sold_ron = get_cont(user_id)
    if sold_ron < suma_ron:
        return "fonduri_insuficiente"
    
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 2. Scadem RON din contul principal
    sold_ron_nou = sold_ron - suma_ron
    cursor.execute("UPDATE conturi SET sold = ? WHERE id = ?", (sold_ron_nou, cont_id))
    
    # 3. Adaugam Valuta in portofel
    # Verificam daca exista deja portofel pentru acea moneda
    cursor.execute("SELECT id, sold FROM portofele WHERE user_id = ? AND valuta = ?", (user_id, moneda_destinatie))
    portofel = cursor.fetchone()
    
    if portofel:
        p_id, p_sold = portofel
        cursor.execute("UPDATE portofele SET sold = ? WHERE id = ?", (p_sold + suma_valuta, p_id))
    else:
        cursor.execute("INSERT INTO portofele (user_id, valuta, sold) VALUES (?, ?, ?)", (user_id, moneda_destinatie, suma_valuta))
        
    conn.commit()
    conn.close()
    
    detalii = f"Cumparat {suma_valuta:.2f} {moneda_destinatie}"
    adauga_tranzactie(user_id, None, "Schimb Valutar", suma_ron, detalii)
    return "succes"

def transfer(user_id, dest_username, suma, moneda="RON"):
    """Transfera bani (RON sau Valuta) catre un alt utilizator."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    # 1. Identificam destinatarul
    cursor.execute("SELECT id FROM users WHERE username = ?", (dest_username,))
    dest = cursor.fetchone()
    if not dest:
        conn.close()
        return "user_inexistent" 

    dest_id = dest[0]
    
    # 2. Verificam sa nu fie transfer catre sine
    if dest_id == user_id:
        conn.close()
        return "self_transfer"

    # --- LOGICA PENTRU RON ---
    if moneda == "RON":
        src_cont_id, src_sold = get_cont(user_id)
        if src_sold < suma:
            conn.close()
            return "fonduri_insuficiente"

        dest_cont_id, dest_sold = get_cont(dest_id)

        # Actualizare solduri
        cursor.execute("UPDATE conturi SET sold = ? WHERE id = ?", (src_sold - suma, src_cont_id))
        cursor.execute("UPDATE conturi SET sold = ? WHERE id = ?", (dest_sold + suma, dest_cont_id))
        
        conn.commit()
        conn.close()
        # Salvam "RON" in detalii_extra pentru consistenta
        adauga_tranzactie(user_id, dest_id, "Transfer", suma, "RON")
        return "succes"

    # --- LOGICA PENTRU VALUTA (EUR, GBP, etc.) ---
    else:
        # Verificam portofelul expeditorului
        cursor.execute("SELECT id, sold FROM portofele WHERE user_id = ? AND valuta = ?", (user_id, moneda))
        src_portofel = cursor.fetchone()

        if not src_portofel or src_portofel[1] < suma:
            conn.close()
            return "fonduri_insuficiente"
            
        src_p_id, src_sold = src_portofel

        # Verificam portofelul destinatarului
        cursor.execute("SELECT id, sold FROM portofele WHERE user_id = ? AND valuta = ?", (dest_id, moneda))
        dest_portofel = cursor.fetchone()

        # Daca destinatarul nu are portofel pentru aceasta moneda, il cream
        if not dest_portofel:
            cursor.execute("INSERT INTO portofele (user_id, valuta, sold) VALUES (?, ?, 0)", (dest_id, moneda))
            dest_p_id = cursor.lastrowid
            dest_sold = 0
        else:
            dest_p_id, dest_sold = dest_portofel

        # Executam transferul
        cursor.execute("UPDATE portofele SET sold = ? WHERE id = ?", (src_sold - suma, src_p_id))
        cursor.execute("UPDATE portofele SET sold = ? WHERE id = ?", (dest_sold + suma, dest_p_id))

        conn.commit()
        conn.close()
        
        # Salvam moneda (ex: "EUR") in detalii_extra
        adauga_tranzactie(user_id, dest_id, "Transfer", suma, moneda)
        return "succes"

# --- ISTORIC ---

def verificare_sold(user_id):
    """Wrapper simplu pentru a vedea soldul RON."""
    _, sold = get_cont(user_id) # get_cont returneaza (id_cont, sold_curent).Folosim _ pentru ca nu ne intereseaza id-ul, ci doar soldul
    return sold # returneaza sold pentru a fi afisat

def get_istoric(user_id):
    conn = sqlite3.connect(DB_NAME) # ne conectam la baza de date
    cursor = conn.cursor() # cream cursorul necesar executarii comenzii SQL

    # cautam tranzactiile din tabelul respectiv ale utilizatorului dat
    # Selectam si coloana detalii_extra pentru a sti moneda
    query = """
        SELECT t.tip, t.suma, t.data, u_dest.username, u_sursa.username, t.sursa_id, t.dest_id, t.detalii_extra
        FROM tranzactii t
        LEFT JOIN users u_dest ON t.dest_id = u_dest.id
        LEFT JOIN users u_sursa ON t.sursa_id = u_sursa.id
        WHERE t.sursa_id = ? OR t.dest_id = ?
        ORDER BY t.data DESC
    """
    cursor.execute(query, (user_id, user_id)) # executam comanda SQL
    rows = cursor.fetchall() # aici salvam tranzactiile
    conn.close() # inchidem conexiunea cu baza de date
    
    istoric_formatat = [] # initializam o lista goala unde vom salva datele pentru interfata
    for r in rows:
        tip, suma, data, dest_name, sursa_name, s_id, d_id, extra = r # despachetam valorile din fiecare tranzactie in variabile individuale
        
        detalii = "" # variabila pentru descrierea tranzactiei
        valoare = "" # variabila pentru suma tranzactiei
        
        # Determinam moneda. Daca e schimb valutar, textul e deja in 'extra'. 
        # Daca e transfer, 'extra' contine codul monedei (RON, EUR, etc).
        moneda_trans = extra if extra else "RON"
        
        # in functie de tipul tranzactiei, formatam descrierea si valoarea
        if tip == "Transfer":
            if s_id == user_id:
                # Trimis
                detalii = f"Către: {dest_name}"
                valoare = f"-{suma} {moneda_trans}"
            else:
                # Primit
                detalii = f"De la: {sursa_name}"
                valoare = f"+{suma} {moneda_trans}"
        
        elif tip == "Retragere":
             valoare = f"-{suma} RON"
             detalii = "Bancomat"
             
        elif tip == "Depunere": 
             valoare = f"+{suma} RON"
             detalii = "Bancomat"
             
        elif tip == "Schimb Valutar":
             # La schimb, 'extra' contine deja un text descriptiv (ex: "Cumparat X EUR")
             # Suma din tranzactie este intotdeauna in RON (costul)
             valoare = f"-{suma} RON"
             detalii = extra 

        istoric_formatat.append((data, tip, detalii, valoare)) # adaugam datele in lista si o returnam
        
    return istoric_formatat