import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
# Importam logica de backend: functiile de autentificare
from auth import login, register
# Importam functiile pentru tranzactii bancare si dictionarul cu ratele de schimb
from operatiuni import depunere, retragere, transfer, verificare_sold, get_istoric, schimb_valutar, get_portofele, CURS_VALUTAR

# --- CONSTANTE DE DESIGN ---
# Definim o paleta de culori pentru a mentine consistenta vizuala a aplicatiei
COLOR_SIDEBAR = "#2c3e50"    # Albastru inchis pentru meniul lateral
COLOR_MAIN_BG = "#ecf0f1"    # Gri deschis pentru fundalul principal
COLOR_ACCENT = "#2980b9"     # Albastru deschis pentru accente
COLOR_TEXT_SIDE = "white"    # Text alb pentru sidebar
COLOR_TEXT_DARK = "#333333"  # Text inchis pentru continut

def start_gui():
    """Functia principala care initializeaza fereastra si bucla aplicatiei."""
    
    # Initializare fereastra principala (root)
    root = tk.Tk()
    root.title("UPBank - Digital Banking")
    root.geometry("950x650") 
    
    # --- STILURI (Theming) ---
    # Folosim ttk.Style pentru a moderniza aspectul widget-urilor standard
    style = ttk.Style()
    style.theme_use('clam') # Tema 'clam' este mai curata decat cea default
    
    # Configuram stilul pentru frame-ul meniului lateral
    style.configure("Sidebar.TFrame", background=COLOR_SIDEBAR)
    
    # Configuram butoanele din meniu (text, font, padding)
    style.configure("Sidebar.TButton", 
                    background=COLOR_SIDEBAR, 
                    foreground=COLOR_TEXT_SIDE, 
                    font=("Segoe UI", 11), 
                    borderwidth=0, 
                    anchor="w",       # Aliniere text la stanga (West)
                    padding=10)
    
    # Definim comportamentul la hover (cand mouse-ul este peste buton)
    style.map("Sidebar.TButton", background=[('active', '#34495e')])

    # Stiluri pentru zona principala de continut
    style.configure("Main.TFrame", background=COLOR_MAIN_BG)
    style.configure("Title.TLabel", background=COLOR_MAIN_BG, foreground=COLOR_TEXT_DARK, font=("Segoe UI", 24, "bold"))
    style.configure("Info.TLabel", background=COLOR_MAIN_BG, foreground="#7f8c8d", font=("Segoe UI", 12))
    
    # --- STARE APLICATIE ---
    # Variabile pentru a tine minte utilizatorul conectat
    current_user = {"id": None, "username": None, "pin": None}
    
    # Variabila care va referi frame-ul din dreapta (unde se schimba ecranele)
    content_frame = None 

    def clear_content():
        """Sterge toate widget-urile din zona dreapta (content_frame) inainte de a afisa o pagina noua."""
        for widget in content_frame.winfo_children():
            widget.destroy()

    # --- ECRAN LOGIN ---
    def show_login_screen():
        # Stergem tot din fereastra principala (util daca venim din Logout)
        for widget in root.winfo_children():
            widget.destroy()
            
        # Frame container care ocupa tot ecranul
        frame = tk.Frame(root, bg=COLOR_MAIN_BG)
        frame.pack(fill="both", expand=True)
        
        # Cutia alba centrata ("cardul" de login)
        box = tk.Frame(frame, bg="white", padx=40, pady=40)
        box.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(box, text="Bine ai venit!", font=("Segoe UI", 20, "bold"), bg="white", fg=COLOR_SIDEBAR).pack(pady=(0, 20))
        
        # Input Username
        tk.Label(box, text="Username", bg="white", anchor="w").pack(fill="x")
        entry_user = ttk.Entry(box, width=30)
        entry_user.pack(pady=5)
        
        # Input PIN (ascuns cu stelute)
        tk.Label(box, text="PIN (4 cifre)", bg="white", anchor="w").pack(fill="x")
        entry_pin = ttk.Entry(box, width=30, show="*")
        entry_pin.pack(pady=5)
        
        def do_login():
            """Logica executata la apasarea butonului Autentificare"""
            u = entry_user.get()
            p = entry_pin.get()
            
            # Apelam functia din backend (auth.py)
            user_data = login(u, p)
            
            if user_data:
                # Daca login e cu succes, salvam datele in memorie
                current_user["id"] = user_data[0]
                current_user["username"] = user_data[1]
                current_user["pin"] = p 
                
                # Construim interfata de dashboard
                build_main_interface() 
                nav_dashboard()        
            else:
                messagebox.showerror("Eroare", "Username sau PIN incorect!")

        def go_register():
            """Navigare catre ecranul de inregistrare"""
            show_register_screen()

        # Butoanele de actiune
        ttk.Button(box, text="Autentificare", command=do_login).pack(pady=20, fill="x")
        tk.Button(box, text="Creează cont nou", command=go_register, bg="white", fg=COLOR_ACCENT, bd=0).pack()

    # --- ECRAN REGISTER ---
    def show_register_screen():
        # Curatam fereastra
        for widget in root.winfo_children():
            widget.destroy()
            
        frame = tk.Frame(root, bg=COLOR_MAIN_BG)
        frame.pack(fill="both", expand=True)
        
        box = tk.Frame(frame, bg="white", padx=40, pady=40)
        box.place(relx=0.5, rely=0.5, anchor="center")
        
        tk.Label(box, text="Înregistrare", font=("Segoe UI", 20, "bold"), bg="white", fg=COLOR_SIDEBAR).pack(pady=(0, 20))
        
        tk.Label(box, text="Username Nou", bg="white", anchor="w").pack(fill="x")
        entry_user = ttk.Entry(box, width=30)
        entry_user.pack(pady=5)
        
        tk.Label(box, text="Setare PIN (4 cifre)", bg="white", anchor="w").pack(fill="x")
        entry_pin = ttk.Entry(box, width=30, show="*")
        entry_pin.pack(pady=5)
        
        def do_register():
            pin_val = entry_pin.get()
            # Validare simpla pentru PIN
            if len(pin_val) != 4 or not pin_val.isdigit():
                messagebox.showerror("Eroare", "PIN-ul trebuie sa contina exact 4 cifre!")
                return

            # Apelam backend-ul pentru creare user
            if register(entry_user.get(), pin_val):
                messagebox.showinfo("Succes", "Cont creat! Te rugam sa te autentifici.")
                show_login_screen()
            else:
                messagebox.showerror("Eroare", "Username deja existent!")

        ttk.Button(box, text="Înregistrează-te", command=do_register).pack(pady=20, fill="x")
        tk.Button(box, text="Înapoi la Login", command=show_login_screen, bg="white", fg=COLOR_ACCENT, bd=0).pack()

    # --- INTERFATA PRINCIPALA (Layout Sidebar + Content) ---
    def build_main_interface():
        # Stergem ecranul de login
        for widget in root.winfo_children():
            widget.destroy()
            
        # 1. Sidebar (Stanga)
        sidebar = ttk.Frame(root, style="Sidebar.TFrame", width=200)
        sidebar.pack(side="left", fill="y")
        
        lbl_title = tk.Label(sidebar, text="UPBank", bg=COLOR_SIDEBAR, fg="white", font=("Segoe UI", 18, "bold"))
        lbl_title.pack(pady=30, padx=20, anchor="w")
        
        # Helper pentru a crea butoane identice in meniu
        def create_menu_btn(text, command):
            btn = ttk.Button(sidebar, text=f"  {text}", style="Sidebar.TButton", command=command)
            btn.pack(fill="x", pady=2, padx=10)
        
        # Adaugam butoanele de navigare
        create_menu_btn("Panou Principal", nav_dashboard)
        create_menu_btn("Depunere", nav_depunere)
        create_menu_btn("Retragere", nav_retragere)
        create_menu_btn("Transfer", nav_transfer)
        create_menu_btn("Schimb Valutar", nav_schimb)
        create_menu_btn("Istoric", nav_istoric)
        
        btn_logout = ttk.Button(sidebar, text="  Deconectare", style="Sidebar.TButton", command=show_login_screen)
        btn_logout.pack(side="bottom", fill="x", pady=20, padx=10)

        # 2. Content Frame (Dreapta) - aici se vor incarca paginile
        nonlocal content_frame
        content_frame = ttk.Frame(root, style="Main.TFrame")
        content_frame.pack(side="right", fill="both", expand=True)

    # --- NAVIGARE: DASHBOARD (Home) ---
    def nav_dashboard():
        clear_content()
        # Luam datele proaspete din baza de date
        sold_ron = verificare_sold(current_user["id"])
        portofele = get_portofele(current_user["id"])
        
        # Titlu si salut
        ttk.Label(content_frame, text=f"Salut, {current_user['username']}!", style="Title.TLabel").pack(pady=(40, 10), padx=40, anchor="w")
        ttk.Label(content_frame, text="Sumar financiar:", style="Info.TLabel").pack(padx=40, anchor="w")
        
        # 1. Card Sold Principal (RON)
        card_ron = tk.Frame(content_frame, bg="white", padx=20, pady=20)
        card_ron.pack(pady=20, padx=40, fill="x")
        tk.Label(card_ron, text="Cont Principal (RON)", font=("Segoe UI", 10), fg="#7f8c8d", bg="white").pack(anchor="w")
        tk.Label(card_ron, text=f"{sold_ron:.2f} RON", font=("Segoe UI", 32, "bold"), fg="#27ae60", bg="white").pack(anchor="w")

        # 2. Carduri Valuta (generate dinamic daca exista)
        if portofele:
            lbl_v = ttk.Label(content_frame, text="Portofel Valutar:", style="Info.TLabel")
            lbl_v.pack(pady=(10, 10), padx=40, anchor="w")
            
            frame_valuta = tk.Frame(content_frame, bg=COLOR_MAIN_BG)
            frame_valuta.pack(padx=40, fill="x")
            
            # Iteram prin fiecare valuta detinuta
            for p in portofele:
                v_card = tk.Frame(frame_valuta, bg="white", padx=15, pady=10)
                v_card.pack(side="left", padx=(0, 15))
                
                # p[0] este simbolul (ex: EUR), p[1] este suma
                tk.Label(v_card, text=p[0], font=("Segoe UI", 10, "bold"), bg="white", fg=COLOR_SIDEBAR).pack()
                tk.Label(v_card, text=f"{p[1]:.2f}", font=("Segoe UI", 14), bg="white", fg="#2980b9").pack()

    # --- NAVIGARE: DEPUNERE ---
    def nav_depunere():
        clear_content()
        ttk.Label(content_frame, text="Depunere Numerar", style="Title.TLabel").pack(pady=(40, 20), padx=40, anchor="w")
        
        frame = tk.Frame(content_frame, bg="white", padx=20, pady=20)
        frame.pack(padx=40, fill="x")
        
        tk.Label(frame, text="Suma de depus (RON):", bg="white").pack(anchor="w", pady=(0,5))
        entry = ttk.Entry(frame, font=("Segoe UI", 12))
        entry.pack(fill="x", pady=(0, 20))
        
        def action():
            try:
                val = float(entry.get())
                # Apelam functia din backend
                depunere(current_user["id"], val)
                messagebox.showinfo("Succes", "Depunere realizată!")
                nav_dashboard() # Ne intoarcem la dashboard
            except:
                messagebox.showerror("Eroare", "Suma invalidă")

        ttk.Button(frame, text="Depune Bani", command=action).pack(anchor="w")

    # --- NAVIGARE: RETRAGERE ---
    def nav_retragere():
        clear_content()
        ttk.Label(content_frame, text="Retragere Numerar", style="Title.TLabel").pack(pady=(40, 20), padx=40, anchor="w")
        
        frame = tk.Frame(content_frame, bg="white", padx=20, pady=20)
        frame.pack(padx=40, fill="x")
        
        tk.Label(frame, text="Suma de retras (RON):", bg="white").pack(anchor="w", pady=(0,5))
        entry = ttk.Entry(frame, font=("Segoe UI", 12))
        entry.pack(fill="x", pady=(0, 20))
        
        def action():
            try:
                val = float(entry.get())
                
                # Masura de securitate: Cerem PIN daca suma e mare
                if val > 100:
                    check_pin = simpledialog.askstring("Confirmare", "Suma > 100 RON. Confirmă PIN:", show='*')
                    if check_pin != current_user["pin"]:
                        messagebox.showerror("Eroare", "PIN Incorect! Tranzacție anulată.")
                        return

                # Incercam retragerea (returneaza False daca nu sunt fonduri)
                if retragere(current_user["id"], val):
                    messagebox.showinfo("Succes", "Retragere realizată!")
                    nav_dashboard()
                else:
                    messagebox.showerror("Eroare", "Fonduri insuficiente!")
            except ValueError:
                messagebox.showerror("Eroare", "Suma invalidă")

        ttk.Button(frame, text="Retrage Bani", command=action).pack(anchor="w")

    # --- NAVIGARE: TRANSFER (Multi-Currency) ---
    def nav_transfer():
        clear_content()
        ttk.Label(content_frame, text="Transfer Bancar", style="Title.TLabel").pack(pady=(40, 20), padx=40, anchor="w")
        
        frame = tk.Frame(content_frame, bg="white", padx=20, pady=20)
        frame.pack(padx=40, fill="x")
        
        # 1. Selectare Moneda (RON + Valutele din sistem)
        tk.Label(frame, text="Moneda transferului:", bg="white").pack(anchor="w", pady=(0,5))
        
        optiuni_moneda = ["RON"] + list(CURS_VALUTAR.keys())
        combo_moneda = ttk.Combobox(frame, values=optiuni_moneda, state="readonly", font=("Segoe UI", 12))
        combo_moneda.current(0) # Default: RON
        combo_moneda.pack(fill="x", pady=(0, 15))

        # 2. Destinatar
        tk.Label(frame, text="Destinatar (username):", bg="white").pack(anchor="w", pady=(0,5))
        entry_dest = ttk.Entry(frame, font=("Segoe UI", 12))
        entry_dest.pack(fill="x", pady=(0, 15))
        
        # 3. Suma
        tk.Label(frame, text="Suma:", bg="white").pack(anchor="w", pady=(0,5))
        entry_suma = ttk.Entry(frame, font=("Segoe UI", 12))
        entry_suma.pack(fill="x", pady=(0, 20))
        
        def action():
            try:
                val = float(entry_suma.get())
                moneda = combo_moneda.get()
               
                # Verificare PIN pentru sume > 100 unitati
                if val > 100:
                    check_pin = simpledialog.askstring("Confirmare", f"Suma > 100 {moneda}. Confirmă PIN:", show='*')
                    if check_pin != current_user["pin"]:
                        messagebox.showerror("Eroare", "PIN Incorect! Tranzacție anulată.")
                        return

                # Apelam functia de transfer cu parametrul moneda
                rezultat = transfer(current_user["id"], entry_dest.get(), val, moneda)
                
                # Verificam rezultatul string returnat de backend
                if rezultat == "succes":
                    messagebox.showinfo("Succes", f"Transfer de {val} {moneda} realizat către {entry_dest.get()}!")
                    nav_dashboard()
                elif rezultat == "fonduri_insuficiente":
                    messagebox.showerror("Eroare", f"Nu ai suficienți {moneda} în cont!")
                elif rezultat == "user_inexistent":
                    messagebox.showerror("Eroare", "Utilizatorul destinatar nu există!")
                elif rezultat == "self_transfer":
                    messagebox.showerror("Eroare", "Nu îți poți trimite bani ție!")
            except ValueError:
                messagebox.showerror("Eroare", "Suma introdusă nu este validă!")

        ttk.Button(frame, text="Trimite Bani", command=action).pack(anchor="w")

    # --- NAVIGARE: SCHIMB VALUTAR ---
    def nav_schimb():
        clear_content()
        ttk.Label(content_frame, text="Schimb Valutar (Cumpărare)", style="Title.TLabel").pack(pady=(40, 20), padx=40, anchor="w")
        
        frame = tk.Frame(content_frame, bg="white", padx=20, pady=20)
        frame.pack(padx=40, fill="x")
        
        tk.Label(frame, text="Alege Moneda pe care vrei să o cumperi:", bg="white").pack(anchor="w", pady=(0,5))
        
        # Dropdown cu valutele disponibile
        combo_valuta = ttk.Combobox(frame, values=list(CURS_VALUTAR.keys()), state="readonly", font=("Segoe UI", 12))
        combo_valuta.current(0)
        combo_valuta.pack(fill="x", pady=(0, 15))
        
        # Label care arata cursul curent (se actualizeaza dinamic)
        lbl_curs = tk.Label(frame, text="", bg="white", fg="#7f8c8d", font=("Segoe UI", 10, "italic"))
        lbl_curs.pack(anchor="w", pady=(0, 15))
        
        # Functie care schimba textul etichetei cand selectam alta valuta
        def update_curs_label(event):
            moneda = combo_valuta.get()
            curs = CURS_VALUTAR[moneda]
            lbl_curs.config(text=f"Curs actual: 1 {moneda} = {curs} RON")
        
        # 'Bind' leaga evenimentul de selectie de functia noastra
        combo_valuta.bind("<<ComboboxSelected>>", update_curs_label)
        update_curs_label(None) # Apelam o data la inceput
        
        tk.Label(frame, text="Suma în RON pe care vrei să o schimbi:", bg="white").pack(anchor="w", pady=(0,5))
        entry_ron = ttk.Entry(frame, font=("Segoe UI", 12))
        entry_ron.pack(fill="x", pady=(0, 20))
        
        def action():
            try:
                suma_ron = float(entry_ron.get())
                moneda_aleasa = combo_valuta.get()
                
                # Check PIN daca suma > 100 RON
                if suma_ron > 100:
                    check_pin = simpledialog.askstring("Confirmare", "Suma > 100 RON. Confirmă PIN:", show='*')
                    if check_pin != current_user["pin"]:
                        messagebox.showerror("Eroare", "PIN Incorect! Tranzacție anulată.")
                        return
                
                res = schimb_valutar(current_user["id"], moneda_aleasa, suma_ron)
                
                if res == "succes":
                    messagebox.showinfo("Succes", f"Ai cumpărat {moneda_aleasa} cu succes!")
                    nav_dashboard()
                elif res == "fonduri_insuficiente":
                    messagebox.showerror("Eroare", "Nu ai suficienți RON pentru această tranzacție!")
                else:
                    messagebox.showerror("Eroare", "A apărut o eroare necunoscută.")
                    
            except ValueError:
                messagebox.showerror("Eroare", "Suma introdusă nu este validă!")

        ttk.Button(frame, text="Efectuează Schimb", command=action).pack(anchor="w")

    # --- NAVIGARE: ISTORIC ---
    def nav_istoric():
        clear_content()
        ttk.Label(content_frame, text="Istoric Tranzacții", style="Title.TLabel").pack(pady=(40, 20), padx=40, anchor="w")
        
        table_frame = tk.Frame(content_frame, bg="white", padx=10, pady=10)
        table_frame.pack(padx=40, fill="both", expand=True)
        
        # Configuram tabelul (Treeview)
        cols = ("Data", "Tip", "Detalii", "Suma")
        tree = ttk.Treeview(table_frame, columns=cols, show="headings", height=15)
        
        # Definim capetele de tabel
        tree.heading("Data", text="Data")
        tree.heading("Tip", text="Tip")
        tree.heading("Detalii", text="Detalii")
        tree.heading("Suma", text="Suma")
        
        # Definim latimea coloanelor
        tree.column("Data", width=140)
        tree.column("Tip", width=120)
        tree.column("Detalii", width=200)
        tree.column("Suma", width=100, anchor="e") # anchor="e" aliniaza sumele la dreapta (est)
        
        # Populam tabelul cu date din DB
        rows = get_istoric(current_user["id"])
        for r in rows:
            # Determinam daca e venit (+) sau cheltuiala (-) pentru colorare
            tag = 'income' if r[3].startswith("+") else 'expense'
            tree.insert("", "end", values=r, tags=(tag,))
        
        # Configuram culorile pentru tag-uri
        tree.tag_configure('income', foreground='green')
        tree.tag_configure('expense', foreground='red')
        
        tree.pack(fill="both", expand=True)

    # Pornire initiala: Afisam ecranul de login
    show_login_screen()
    # Pornim bucla principala de evenimente (asteapta click-uri, tastatura)
    root.mainloop()