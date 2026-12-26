import sqlite3
from pathlib import Path

# Chemins des fichiers
BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "sql" / "tourism.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"
SEED_PATH = BASE_DIR / "database" / "seed.sql"

# Créer le dossier si nécessaire
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

# Connexion à SQLite
connection = sqlite3.connect(DB_PATH)
connection.execute("PRAGMA foreign_keys = ON")

try:
    cursor = connection.cursor()

    # Création des tables
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    cursor.executescript(schema)

    # Insertion des données
    seed = SEED_PATH.read_text(encoding="utf-8")
    cursor.executescript(seed)

    connection.commit()

    print("Base de données initialisée avec succès !")
    print(f"Emplacement : {DB_PATH}")

except sqlite3.Error as error:
    connection.rollback()
    print("Erreur SQLite :", error)

finally:
    connection.close()