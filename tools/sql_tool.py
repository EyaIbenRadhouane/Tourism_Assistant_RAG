
import os
import re
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

DB_PATH = BASE_DIR / "data" / "sql" / "tourism.db"

load_dotenv(BASE_DIR / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY introuvable dans le fichier .env")

client = Groq(api_key=GROQ_API_KEY)


# ==========================================
# 2. STRUCTURE DE LA BASE DE DONNEES
# ==========================================

DATABASE_SCHEMA = """
Table regions:
- id_region (INTEGER, PRIMARY KEY)
- nom_region (TEXT)

Table destinations:
- id_destination (INTEGER, PRIMARY KEY)
- nom_destination (TEXT)
- type_tourisme (TEXT)
- id_region (INTEGER, FOREIGN KEY)

Table activites:
- id_activite (INTEGER, PRIMARY KEY)
- nom_activite (TEXT)
- id_destination (INTEGER, FOREIGN KEY)

Relations:
- destinations.id_region = regions.id_region
- activites.id_destination = destinations.id_destination
"""


# ==========================================
# 3. GENERATION SQL AVEC GROQ
# ==========================================

def generate_sql(question: str) -> str:

    prompt = f"""
Tu es un expert en SQL et en bases de données SQLite.

Ta mission est de transformer une question en français
en une requête SQL valide.

Structure de la base :

{DATABASE_SCHEMA}

Règles obligatoires :
- Génère uniquement une requête SQL SELECT.
- Tu peux utiliser JOIN, WHERE, GROUP BY, ORDER BY et COUNT.
- N'utilise jamais INSERT, UPDATE, DELETE ou DROP.
- N'invente aucune table ni colonne.
- N'ajoute aucune explication.
- Ne retourne pas de bloc Markdown.
- Pour les comparaisons de texte, utilise COLLATE NOCASE afin de ne pas être sensible aux majuscules et minuscules.
- Limite les résultats à 50 lignes lorsque cela est pertinent.

Question utilisateur :
{question}

Requête SQL :
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": "Tu génères des requêtes SQL SQLite en lecture seule."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0
    )

    sql = response.choices[0].message.content.strip()

    # Nettoyage éventuel du Markdown
    sql = re.sub(r"^```(?:sql)?\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"\s*```$", "", sql)

    return sql.strip()


# ==========================================
# 4. VALIDATION DE LA REQUETE
# ==========================================

def validate_sql(sql: str):

    cleaned_sql = sql.strip()

    # Une seule instruction SQL
    if ";" in cleaned_sql.rstrip(";"):
        raise ValueError("Plusieurs instructions SQL sont interdites.")

    # Autoriser uniquement SELECT ou WITH
    if not re.match(r"^(SELECT|WITH)\b", cleaned_sql, re.IGNORECASE):
        raise ValueError("Seules les requêtes SELECT sont autorisées.")

    # Refuser les commentaires SQL
    if "--" in cleaned_sql or "/*" in cleaned_sql:
        raise ValueError("Les commentaires SQL sont interdits.")


# ==========================================
# 5. EXECUTION SQL EN LECTURE SEULE
# ==========================================

def execute_sql(sql: str):

    validate_sql(sql)

    if not DB_PATH.is_file():
        raise FileNotFoundError(
            f"Base de données introuvable : {DB_PATH}"
        )

    print("Base SQLite utilisée :", DB_PATH)
    database_uri = DB_PATH.resolve().as_uri() + "?mode=ro"
    connection = sqlite3.connect(
        database_uri,
        uri=True
    )

    connection.row_factory = sqlite3.Row

    try:
        # Interdire les opérations de modification
        connection.set_authorizer(read_only_authorizer)

        # Limiter le temps d'exécution
        connection.set_progress_handler(
            lambda: 1,
            1000000
        )

        cursor = connection.cursor()
        cursor.execute(sql)

        columns = [
            description[0]
            for description in cursor.description or []
        ]

        rows = cursor.fetchmany(50)

        return {
            "columns": columns,
            "rows": [dict(row) for row in rows],
            "row_count": len(rows)
        }

    finally:
        connection.close()


# ==========================================
# 6. AUTORISATION SQLITE
# ==========================================

def read_only_authorizer(action, arg1, arg2, database, trigger):

    allowed_actions = {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_READ,
        sqlite3.SQLITE_FUNCTION,
    }

    if hasattr(sqlite3, "SQLITE_RECURSIVE"):
        allowed_actions.add(sqlite3.SQLITE_RECURSIVE)

    if action in allowed_actions:
        return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY


# ==========================================
# 7. OUTIL PRINCIPAL
# ==========================================

def sql_retrieval(question: str):

    if not question or not question.strip():
        raise ValueError("La question ne peut pas être vide.")

    sql = generate_sql(question)

    result = execute_sql(sql)

    return {
        "question": question,
        "sql_query": sql,
        "columns": result["columns"],
        "results": result["rows"],
        "row_count": result["row_count"]
    }
