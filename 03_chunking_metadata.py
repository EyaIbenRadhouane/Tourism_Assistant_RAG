
import json
from pathlib import Path

# ==========================================
# 1. Configuration
# ==========================================

INPUT_FILE = Path("data/processed/documents.json")
OUTPUT_FILE = Path("data/processed/chunks.json")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


# ==========================================
# 2. Fonction de découpage du texte
# ==========================================

def split_text(text):

    chunks = []

    start = 0

    while start < len(text):

        # Déterminer la fin du morceau
        end = start + CHUNK_SIZE

        # Extraire le morceau de texte
        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        # Arrêter si nous sommes à la fin du texte
        if end >= len(text):
            break

        # Avancer en tenant compte du chevauchement
        start = end - CHUNK_OVERLAP

    return chunks


# ==========================================
# 3. Charger les documents extraits
# ==========================================

def load_documents():

    if not INPUT_FILE.exists():
        print("Erreur : documents.json introuvable.")
        return []

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# ==========================================
# 4. Créer les chunks et leurs métadonnées
# ==========================================

def create_chunks(documents):

    all_chunks = []

    for document in documents:

        text = document["text"]

        # Découper le texte de chaque page
        text_chunks = split_text(text)

        for chunk in text_chunks:

            chunk_data = {
                "chunk_id": len(all_chunks) + 1,
                "source": document["source"],
                "page": document["page"],
                "text": chunk
            }

            all_chunks.append(chunk_data)

    return all_chunks


# ==========================================
# 5. Enregistrer les chunks
# ==========================================

def save_chunks(chunks):

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("Fichier enregistré :", OUTPUT_FILE)


# ==========================================
# 6. Programme principal
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       CHUNKING ET METADATA")
    print("===================================")

    documents = load_documents()

    if documents:

        chunks = create_chunks(documents)

        save_chunks(chunks)

        print("\nNombre de pages traitées :", len(documents))
        print("Nombre total de chunks :", len(chunks))

        if chunks:
            print("\nExemple de chunk :")
            print("ID :", chunks[0]["chunk_id"])
            print("Source :", chunks[0]["source"])
            print("Page :", chunks[0]["page"])
            print("Texte :", chunks[0]["text"][:300])

    else:
        print("\nAucun document à traiter.")

    print("\n===================================")
    print("          FIN DU CHUNKING")
    print("===================================")
