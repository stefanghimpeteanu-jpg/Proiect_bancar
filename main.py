import sys
from auth import login, register
from operatiuni import depunere, retragere, transfer, verificare_sold, get_istoric
from database import init_db

def start_app():
    # Initializam baza de date la pornire
    init_db()

    while True:
        print("\n=== BANCA POLITEHNICA ===")
        print("1. Register")
        print("2. Login")
        print("3. Exit")

        choice = input("Alege optiunea: ")

        # --- REGISTER ---
        if choice == "1":
            username = input("Username: ")
            
            # Validare PIN la inregistrare (sa aiba exact 4 cifre)
            while True:
                pin = input("Set PIN (4 cifre): ")
                if len(pin) == 4 and pin.isdigit():
                    break
                else:
                    print(">> EROARE: PIN-ul trebuie sa contina exact 4 cifre!")
            
            if register(username, pin):
                print(">> Cont creat cu succes!")
            else:
                print(">> Username deja exista!")

        # --- LOGIN ---
        elif choice == "2":
            username = input("Username: ")
            pin_input = input("Introdu PIN: ")
            
            user = login(username, pin_input)

            if user:
                user_id = user[0]
                user_name = user[1]
                # Salvam PIN-ul curent in memorie pentru a-l verifica la tranzactii mari
                current_session_pin = pin_input 
                
                print(f"\n>> Bine ai venit, {user_name}!")

                # --- MENIU OPERATIUNI (Dupa login) ---
                while True:
                    print("\n--- Meniu Operatiuni ---")
                    print("1. Depunere")
                    print("2. Retragere")
                    print("3. Transfer")
                    print("4. Verificare sold")
                    print("5. Istoric Tranzactii")
                    print("6. Logout")

                    opt = input("Alege optiunea: ")

                    # 1. DEPUNERE
                    if opt == "1":
                        try:
                            suma = float(input("Suma de depus: "))
                            depunere(user_id, suma)
                            print(">> Depunere realizata cu succes!")
                        except ValueError:
                            print(">> Suma invalida!")

                    # 2. RETRAGERE
                    elif opt == "2":
                        try:
                            suma = float(input("Suma de retras: "))
                            
                            # Verificare suplimentara PIN daca suma > 100
                            permisiune = True
                            if suma > 100:
                                print(">> INFO: Pentru sume peste 100 RON este necesara confirmarea PIN-ului.")
                                check_pin = input("Confirma PIN: ")
                                if check_pin != current_session_pin:
                                    print(">> EROARE: PIN incorect! Tranzactie anulata.")
                                    permisiune = False
                            
                            if permisiune:
                                if retragere(user_id, suma):
                                    print(">> Retragere realizata cu succes!")
                                else:
                                    print(">> Fonduri insuficiente!")
                        except ValueError:
                            print(">> Suma invalida!")

                    # 3. TRANSFER
                    elif opt == "3":
                        dest = input("Username destinatar: ")
                        try:
                            suma = float(input("Suma de transferat: "))
                            
                            # Verificare suplimentara PIN daca suma > 100
                            permisiune = True
                            if suma > 100:
                                print(">> INFO: Pentru sume peste 100 RON este necesara confirmarea PIN-ului.")
                                check_pin = input("Confirma PIN: ")
                                if check_pin != current_session_pin:
                                    print(">> EROARE: PIN incorect! Tranzactie anulata.")
                                    permisiune = False

                            if permisiune:
                                rezultat = transfer(user_id, dest, suma)
                                
                                if rezultat == "succes":
                                    print(">> Transfer realizat cu succes!")
                                elif rezultat == "fonduri_insuficiente":
                                    print(">> EROARE: Nu ai suficienti bani!")
                                elif rezultat == "user_inexistent":
                                    print(">> EROARE: Destinatarul nu exista!")
                                elif rezultat == "self_transfer":
                                    print(">> EROARE: Nu iti poti transfera tie!")
                        except ValueError:
                             print(">> Suma invalida!")

                    # 4. VERIFICARE SOLD
                    elif opt == "4":
                        sold = verificare_sold(user_id)
                        print(f">> Sold curent: {sold} RON")

                    # 5. ISTORIC
                    elif opt == "5":
                        print("\n--- ISTORIC ---")
                        rows = get_istoric(user_id)
                        if not rows:
                            print("Nu exista tranzactii.")
                        else:
                            # Header tabel
                            print(f"{'Data':<20} | {'Tip':<10} | {'Detalii':<20} | {'Suma'}")
                            print("-" * 65)
                            for r in rows:
                                # r[0]=Data, r[1]=Tip, r[2]=Detalii, r[3]=Suma
                                print(f"{r[0]:<20} | {r[1]:<10} | {r[2]:<20} | {r[3]}")

                    # 6. LOGOUT
                    elif opt == "6":
                        print(">> Logout...")
                        break

                    else:
                        print("Optiune invalida!")

            else:
                print(">> Login esuat! Username sau PIN gresit.")

        # --- EXIT ---
        elif choice == "3":
            print("La revedere!")
            break
        else:
            print("Optiune invalida!")

if __name__ == "__main__":
    start_app()