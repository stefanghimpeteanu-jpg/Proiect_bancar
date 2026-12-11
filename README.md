# UPBank - Aplicație Bancară (Desktop GUI)

Aplicație bancară cu interfață grafică realizată în Python (Tkinter) și bază de date locală SQLite, care simulează operațiunile esențiale ale unui cont digital.

## Funcționalități
* Autentificare și înregistrare: creare cont nou și conectare securizată pe bază de username și PIN din 4 cifre.
* Panou principal (Dashboard): afișarea soldului principal în RON și a portofelelor valutare.
* Depunere și retragere: gestionarea numerarului în contul principal, cu confirmare prin PIN pentru sume mai mari de 100 RON.
* Transfer bancar multi-valută: transferuri în RON sau valută între utilizatorii înregistrați.
* Schimb valutar: cumpărare de valută (EUR, GBP, USD, CHF) folosind fondurile din contul RON.
* Istoric tranzacții: tabel detaliat cu toate operațiunile efectuate, data și suma.

## Tehnologii folosite
* Python 3 (fără biblioteci externe necesare)
* Tkinter (interfață grafică)
* SQLite3 (bază de date locală)

## Cum se pornește aplicația
1. Descarcă sau clonează acest repository.
2. Rulează fișierul principal (nu necesită instalarea niciunui pachet suplimentar):
   ```bash
   python aplicatie.py
  ```
