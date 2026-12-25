
import json
from pathlib import Path

# ==========================================
# 1. CONFIGURATION
# ==========================================

INPUT_FILE = Path("data/processed/documents.json")
OUTPUT_FILE = Path("data/processed/selected_documents.json")

# Pages originales à conserver pour chaque document
selected_pages = {
    "document_01_banque_mondiale.pdf": [
        10, 48, 50, 51, 53, 74, 84, 86,
        88, 91, 92, 94, 95, 96, 100, 104
    ],

    "document_02_giz.pdf": [
        1, 2
    ],

    "document_03_bct.pdf": [
        91, 92
    ],

    "document_04_ontt.pdf": [
        18, 38, 42, 62, 82
    ]
}

# ==========================================
# 2. CHARGEMENT DES DOCUMENTS
# ==========================================

print("===================================")
print("       SELECTION DU CORPUS")
print("===================================")

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Fichier introuvable : {INPUT_FILE}"
    )

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    documents = json.load(file)

print(f"\nPages disponibles : {len(documents)}")

# ==========================================
# 3. SELECTION DES PAGES
# ==========================================

selected_documents = []

for document in documents:

    source = document.get("source")
    page = document.get("page")

    if source in selected_pages and page in selected_pages[source]:

        selected_documents.append(document)

# ==========================================
# 4. VERIFICATION DU CORPUS
# ==========================================

print("\nREPARTITION DU CORPUS")
print("-----------------------------------")

for source, pages in selected_pages.items():

    selected = [
        doc for doc in selected_documents
        if doc.get("source") == source
    ]

    print(f"\nDocument : {source}")
    print(f"Pages sélectionnées : {len(selected)}")
    print(
        "Pages originales :",
        [doc["page"] for doc in selected]
    )

# ==========================================
# 5. VERIFICATION DU NOMBRE TOTAL
# ==========================================

print("\n===================================")
print("          BILAN FINAL")
print("===================================")

print(f"Nombre de pages sélectionnées : {len(selected_documents)}")
print(f"Nombre de documents utilisés : {len(set(doc['source'] for doc in selected_documents))}")

if len(selected_documents) != 25:
    print("\nATTENTION : le nombre de pages obtenu est différent de 25.")
    print("Vérifie les numéros de pages et les noms des fichiers.")
else:
    print("\nSUCCES : le corpus contient exactement 25 pages.")

# ==========================================
# 6. SAUVEGARDE
# ==========================================

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(
        selected_documents,
        file,
        ensure_ascii=False,
        indent=4
    )

print(f"\nFichier sauvegardé : {OUTPUT_FILE}")

print("\n===================================")
print("       FIN DE LA SELECTION")
print("===================================")
