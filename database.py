import sqlite3
import os

# Dossier data / base sans internet
BASE_DIR = os.path.dirname(__file__)
DB_PATH = os.path.join(BASE_DIR, "data", "mon_ecole.db")

def creer_base():
    os.makedirs(os.path.join(BASE_DIR, "data"), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # TABLE CLASSES - Maternelle, Primaire, College, Lycee
    cur.execute("""
    CREATE TABLE IF NOT EXISTS classes (
        id INTEGER PRIMARY KEY,
        nom TEXT,
        niveau TEXT
    )
    """)

    # TABLE ELEVES - Inscription
    cur.execute("""
    CREATE TABLE IF NOT EXISTS eleves (
        id INTEGER PRIMARY KEY,
        nom TEXT,
        prenom TEXT,
        classe TEXT,
        parent TEXT,
        telephone TEXT,
        frais_total INTEGER,
        frais_paye INTEGER
    )
    """)

    # TABLE PROFS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS profs (
        id INTEGER PRIMARY KEY,
        nom TEXT,
        matiere TEXT,
        classe TEXT
    )
    """)

    # TABLE NOTES + BULLETINS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY,
        eleve_id INTEGER,
        matiere TEXT,
        note REAL
    )
    """)

    # Les classes par defaut
    classes = [
        ("Petite Section", "Maternelle"),
        ("Moyenne Section", "Maternelle"),
        ("Grande Section", "Maternelle"),
        ("CI", "Primaire"),
        ("CP", "Primaire"),
        ("CE1", "Primaire"),
        ("CE2", "Primaire"),
        ("CM1", "Primaire"),
        ("CM2", "Primaire"),
        ("7eme", "College"),
        ("8eme", "College"),
        ("9eme", "College"),
        ("10eme", "College"),
        ("11eme Sciences", "Lycee"),
        ("11eme Lettres", "Lycee"),
        ("12eme Sciences", "Lycee"),
        ("12eme Lettres", "Lycee"),
        ("Terminale Sciences", "Lycee"),
        ("Terminale Lettres", "Lycee"),
    ]
    for nom, niveau in classes:
        cur.execute("INSERT OR IGNORE INTO classes (id, nom, niveau) VALUES (NULL, ?, ?)", (nom, niveau))

    conn.commit()
    conn.close()
    print("Base EduKola creee : OK - Sans Internet")

if __name__ == "__main__":
    creer_base()