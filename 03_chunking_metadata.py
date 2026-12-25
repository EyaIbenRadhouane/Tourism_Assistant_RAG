
import json
from pathlib import Path

# ==========================================
# 1. CONFIGURATION
# ==========================================

INPUT_FILE = Path("data/processed/selected_documents.json")
OUTPUT_FILE = Path("data/processed/chunks.json")

CHUNK_SIZE = 800
CHUNK_OVERLAP = 150


# ==========================================
# 2. FONCTION DE DECOUPAGE DU TEXTE
# ==========================================

def split_text(text):

    chunks = []

    start = 0

    while start < len(text):

        end = start + CHUNK_SIZE

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(text):
            break

        start = end - CHUNK_OVERLAP

    return chunks


# ==========================================
# 3. CHARGER LES DOCUMENTS SELECTIONNES
# ==========================================

def load_documents():

    if not INPUT_FILE.exists():
        print("Erreur : selected_documents.json introuvable.")
        return []

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


# ==========================================
# 4. CREER LES CHUNKS ET METADONNEES
# ==========================================

def create_chunks(documents):

    all_chunks = []

    for document in documents:

        text = document["text"]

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
# 5. ENREGISTRER LES CHUNKS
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
# 6. PROGRAMME PRINCIPAL
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       CHUNKING ET METADATA")
    print("===================================")

    documents = load_documents()

    if documents:

        chunks = create_chunks(documents)

        save_chunks(chunks)

        print("\nNombre de pages traitees :", len(documents))
        print("Nombre total de chunks :", len(chunks))

        print("\nNombre de chunks par document :")

        for source in sorted(set(doc["source"] for doc in documents)):

            count = sum(
                1 for chunk in chunks
                if chunk["source"] == source
            )

            print(f"{source} : {count} chunks")

        if chunks:

            print("\nExemple de chunk :")
            print("ID :", chunks[0]["chunk_id"])
            print("Source :", chunks[0]["source"])
            print("Page originale :", chunks[0]["page"])
            print("Texte :", chunks[0]["text"][:300])

    else:

        print("\nAucun document a traiter.")

    print("\n===================================")
    print("          FIN DU CHUNKING")
    print("===================================")
