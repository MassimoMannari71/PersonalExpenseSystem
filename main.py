import sqlite3
import os
from datetime import datetime

DB_NAME = "expenses.db"


# ==========================
#  SEZIONE: DATABASE
# ==========================

def get_connection():
    return sqlite3.connect(DB_NAME)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    # Tabella categorie
    cur.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        );
    """)

    # Tabella budget
    cur.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            month INTEGER NOT NULL,
            year INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
    """)

    # Tabella spese
    cur.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            date TEXT NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id)
        );
    """)

    conn.commit()
    conn.close()


# ==========================
#  SEZIONE: UTILITÀ
# ==========================

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def pause():
    input("\nPremi INVIO per continuare...")


def input_float(prompt):
    while True:
        value = input(prompt)
        try:
            return float(value.replace(",", "."))
        except ValueError:
            print("Valore non valido. Inserisci un numero.")


def input_int(prompt):
    while True:
        value = input(prompt)
        if value.isdigit():
            return int(value)
        print("Valore non valido. Inserisci un numero intero.")


def choose_category():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM categories ORDER BY name;")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("Nessuna categoria presente. Creane una prima.")
        return None

    print("\nCategorie disponibili:")
    for cid, name in rows:
        print(f"{cid} - {name}")

    while True:
        cat_id = input_int("Seleziona l'ID della categoria: ")
        if any(cid == cat_id for cid, _ in rows):
            return cat_id
        print("ID categoria non valido.")


# ==========================
#  SEZIONE: CATEGORIE
# ==========================

def add_category():
    clear_screen()
    print("=== Aggiungi categoria ===")
    name = input("Nome categoria: ").strip()

    if not name:
        print("Nome categoria non può essere vuoto.")
        pause()
        return

    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO categories (name) VALUES (?);", (name,))
        conn.commit()
        print("Categoria aggiunta con successo.")
    except sqlite3.IntegrityError:
        print("Categoria già esistente.")
    finally:
        conn.close()
    pause()


def list_categories():
    clear_screen()
    print("=== Elenco categorie ===")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM categories ORDER BY name;")
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("Nessuna categoria presente.")
    else:
        for cid, name in rows:
            print(f"{cid} - {name}")
    pause()


def delete_category():
    clear_screen()
    print("=== Elimina categoria ===")
    cat_id = choose_category()
    if cat_id is None:
        pause()
        return

    conn = get_connection()
    cur = conn.cursor()

    # Controllo se ci sono spese collegate
    cur.execute("SELECT COUNT(*) FROM expenses WHERE category_id = ?;", (cat_id,))
    count_expenses = cur.fetchone()[0]

    if count_expenses > 0:
        print("Impossibile eliminare: ci sono spese associate a questa categoria.")
        conn.close()
        pause()
        return

    cur.execute("DELETE FROM categories WHERE id = ?;", (cat_id,))
    conn.commit()
    conn.close()
    print("Categoria eliminata.")
    pause()


def categories_menu():
    while True:
        clear_screen()
        print("=== Gestione categorie ===")
        print("1. Aggiungi categoria")
        print("2. Elenca categorie")
        print("3. Elimina categoria")
        print("0. Torna al menu principale")

        choice = input("Scelta: ").strip()

        if choice == "1":
            add_category()
        elif choice == "2":
            list_categories()
        elif choice == "3":
            delete_category()
        elif choice == "0":
            break
        else:
            print("Scelta non valida.")
            pause()


# ==========================
#  SEZIONE: SPESE
# ==========================

def add_expense():
    clear_screen()
    print("=== Aggiungi spesa ===")
    cat_id = choose_category()
    if cat_id is None:
        pause()
        return

    amount = input_float("Importo spesa: ")
    description = input("Descrizione (opzionale): ").strip()
    date_str = input("Data (YYYY-MM-DD, vuoto = oggi): ").strip()

    if not date_str:
        date_str = datetime.today().strftime("%Y-%m-%d")

    # Controllo formato data semplice
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        print("Formato data non valido. Uso la data di oggi.")
        date_str = datetime.today().strftime("%Y-%m-%d")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO expenses (category_id, amount, description, date)
        VALUES (?, ?, ?, ?);
    """, (cat_id, amount, description, date_str))
    conn.commit()
    conn.close()
    print("Spesa aggiunta con successo.")
    pause()


def list_expenses():
    clear_screen()
    print("=== Elenco spese ===")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT e.id, c.name, e.amount, e.description, e.date
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        ORDER BY e.date DESC;
    """)
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("Nessuna spesa registrata.")
    else:
        for eid, cname, amount, desc, date_str in rows:
            print(f"{eid} - {date_str} - {cname} - {amount:.2f} € - {desc}")
    pause()


def expenses_menu():
    while True:
        clear_screen()
        print("=== Gestione spese ===")
        print("1. Aggiungi spesa")
        print("2. Elenca spese")
        print("0. Torna al menu principale")

        choice = input("Scelta: ").strip()

        if choice == "1":
            add_expense()
        elif choice == "2":
            list_expenses()
        elif choice == "0":
            break
        else:
            print("Scelta non valida.")
            pause()


# ==========================
#  SEZIONE: BUDGET
# ==========================

def set_budget():
    clear_screen()
    print("=== Imposta budget ===")
    cat_id = choose_category()
    if cat_id is None:
        pause()
        return

    amount = input_float("Importo budget: ")
    month = input_int("Mese (1-12): ")
    year = input_int("Anno (es. 2026): ")

    conn = get_connection()
    cur = conn.cursor()

    # Controllo se esiste già un budget per quella categoria/mese/anno
    cur.execute("""
        SELECT id FROM budgets
        WHERE category_id = ? AND month = ? AND year = ?;
    """, (cat_id, month, year))
    row = cur.fetchone()

    if row:
        # Aggiorno
        cur.execute("""
            UPDATE budgets
            SET amount = ?
            WHERE id = ?;
        """, (amount, row[0]))
        print("Budget aggiornato.")
    else:
        # Inserisco
        cur.execute("""
            INSERT INTO budgets (category_id, amount, month, year)
            VALUES (?, ?, ?, ?);
        """, (cat_id, amount, month, year))
        print("Budget inserito.")

    conn.commit()
    conn.close()
    pause()


def list_budgets():
    clear_screen()
    print("=== Elenco budget ===")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT b.id, c.name, b.amount, b.month, b.year
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        ORDER BY b.year DESC, b.month DESC, c.name;
    """)
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("Nessun budget impostato.")
    else:
        for bid, cname, amount, month, year in rows:
            print(f"{bid} - {month:02d}/{year} - {cname} - {amount:.2f} €")
    pause()


def budget_menu():
    while True:
        clear_screen()
        print("=== Gestione budget ===")
        print("1. Imposta/aggiorna budget")
        print("2. Elenca budget")
        print("0. Torna al menu principale")

        choice = input("Scelta: ").strip()

        if choice == "1":
            set_budget()
        elif choice == "2":
            list_budgets()
        elif choice == "0":
            break
        else:
            print("Scelta non valida.")
            pause()


# ==========================
#  SEZIONE: REPORT
# ==========================

def report_total_expenses():
    clear_screen()
    print("=== Report: Totale spese ===")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT SUM(amount) FROM expenses;")
    total = cur.fetchone()[0]
    conn.close()

    if total is None:
        total = 0.0

    print(f"Totale spese registrate: {total:.2f} €")
    pause()


def report_expenses_by_category():
    clear_screen()
    print("=== Report: Spese per categoria ===")
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.name, SUM(e.amount) as total
        FROM expenses e
        JOIN categories c ON e.category_id = c.id
        GROUP BY c.name
        ORDER BY total DESC;
    """)
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("Nessuna spesa registrata.")
    else:
        for cname, total in rows:
            print(f"{cname}: {total:.2f} €")
    pause()


def report_budget_vs_expenses():
    clear_screen()
    print("=== Report: Budget vs Spese ===")
    month = input_int("Mese (1-12): ")
    year = input_int("Anno (es. 2026): ")

    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.name,
               b.amount AS budget,
               IFNULL(SUM(e.amount), 0) AS spent
        FROM budgets b
        JOIN categories c ON b.category_id = c.id
        LEFT JOIN expenses e
            ON e.category_id = b.category_id
           AND strftime('%m', e.date) = printf('%02d', ?)
           AND strftime('%Y', e.date) = ?
        WHERE b.month = ? AND b.year = ?
        GROUP BY c.name, b.amount;
    """, (month, year, month, year))
    rows = cur.fetchall()
    conn.close()

    if not rows:
        print("Nessun budget impostato per questo mese/anno.")
    else:
        for cname, budget, spent in rows:
            diff = budget - spent
            print(f"Categoria: {cname}")
            print(f"  Budget: {budget:.2f} €")
            print(f"  Speso:  {spent:.2f} €")
            print(f"  Differenza (budget - speso): {diff:.2f} €")
            print("-" * 40)
    pause()


def report_menu():
    while True:
        clear_screen()
        print("=== Report ===")
        print("1. Totale spese")
        print("2. Spese per categoria")
        print("3. Budget vs spese per mese")
        print("0. Torna al menu principale")

        choice = input("Scelta: ").strip()

        if choice == "1":
            report_total_expenses()
        elif choice == "2":
            report_expenses_by_category()
        elif choice == "3":
            report_budget_vs_expenses()
        elif choice == "0":
            break
        else:
            print("Scelta non valida.")
            pause()


# ==========================
#  MENU PRINCIPALE
# ==========================

def main_menu():
    while True:
        clear_screen()
        print("=== Personal Expense System ===")
        print("1. Gestione categorie")
        print("2. Gestione spese")
        print("3. Gestione budget")
        print("4. Report")
        print("0. Esci")

        choice = input("Scelta: ").strip()

        if choice == "1":
            categories_menu()
        elif choice == "2":
            expenses_menu()
        elif choice == "3":
            budget_menu()
        elif choice == "4":
            report_menu()
        elif choice == "0":
            print("Uscita dal programma...")
            break
        else:
            print("Scelta non valida.")
            pause()


if __name__ == "__main__":
    init_db()
    main_menu()
