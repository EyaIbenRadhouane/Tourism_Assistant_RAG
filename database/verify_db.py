import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "sql" / "tourism.db"

connection = sqlite3.connect(DB_PATH)
connection.execute("PRAGMA foreign_keys = ON")

cursor = connection.cursor()

# Vérifier le nombre d'enregistrements
for table in ["regions", "destinations", "activites"]:
    cursor.execute(f"SELECT COUNT(*) FROM {table}")
    count = cursor.fetchone()[0]
    print(f"{table} : {count} enregistrements")

# Afficher les destinations avec leur région
print("\nDESTINATIONS ET REGIONS")
cursor.execute("""
    SELECT
        d.nom_destination,
        d.type_tourisme,
        r.nom_region
    FROM destinations d
    JOIN regions r ON d.id_region = r.id_region
    ORDER BY r.nom_region, d.nom_destination
""")

for row in cursor.fetchall():
    print(row)

# Vérifier les clés étrangères
cursor.execute("PRAGMA foreign_key_check")
errors = cursor.fetchall()

print("\nVERIFICATION DES CLES ETRANGERES")
if errors:
    print("Erreurs détectées :", errors)
else:
    print("Aucune erreur de clé étrangère.")

connection.close()