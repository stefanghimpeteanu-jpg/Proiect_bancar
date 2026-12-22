# UPBank - Banking Application (Desktop GUI)

Banking application with a graphical user interface built in Python (Tkinter) and a local SQLite database, simulating the essential operations of a digital account.

## Features

- Authentication and registration: creating a new account and secure login using a username and a 4-digit PIN.
- Main Dashboard: displaying the main balance in RON and the foreign currency wallets.
- Deposit and withdrawal: managing cash in the main account, with PIN confirmation for amounts over 100 RON.
- Multi-currency bank transfer: transfers in RON or foreign currency between registered users.
- Currency exchange: buying foreign currency (EUR, GBP, USD, CHF) using funds from the RON account.
- Transaction history: detailed table with all completed operations, date, and amount.

## Technologies Used

- Python 3 (no external libraries required)
- Tkinter (graphical user interface)
- SQLite3 (local database)

## How to Run the Application

1. Download or clone this repository.
2. Run the main file (no additional package installation required):
```bash
python aplicatie.py
