
import json
import numpy as np
import chromadb

from pathlib import Path


# ==========================================
# 1. Configuration
# ==========================================

CHUNKS_FILE = Path("data/processed/chunks.json")
EMBEDDINGS_FILE = Path("data/processed/embeddings.npy")

CHROMA_PATH = Path("data/chroma_db")

COLLECTION_NAME = "tourism_tunisia"


# ==========================================
# 2. Charger les chunks
# ==========================================

def load_chunks():

    if not CHUNKS_FILE.exists():
        raise FileNotFoundError("chunks.json introuvable.")

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    print("Nombre de chunks chargés :", len(chunks))

    return chunks


# ==========================================
# 3. Charger les embeddings
# ==========================================

def load_embeddings():

    if not EMBEDDINGS_FILE.exists():
        raise FileNotFoundError("embeddings.npy introuvable.")

    embeddings = np.load(EMBEDDINGS_FILE)

    print("Dimensions des embeddings :", embeddings.shape)

    return embeddings


# ==========================================
# 4. Initialiser ChromaDB
# ==========================================

def initialize_chroma():

    CHROMA_PATH.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"description": "Corpus touristique de la Tunisie"}
    )

    return collection


# ==========================================
# 5. Indexer les données
# ==========================================

def index_documents(collection, chunks, embeddings):

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Le nombre de chunks ne correspond pas "
            "au nombre d'embeddings."
        )

    # Ajouter les données par lots
    batch_size = 100

    for start in range(0, len(chunks), batch_size):

        end = start + batch_size

        batch_chunks = chunks[start:end]
        batch_embeddings = embeddings[start:end]

        ids = [
            str(chunk["chunk_id"])
            for chunk in batch_chunks
        ]

        texts = [
            chunk["text"]
            for chunk in batch_chunks
        ]

        metadatas = [
            {
                "source": chunk["source"],
                "page": chunk["page"],
                "chunk_id": chunk["chunk_id"]
            }
            for chunk in batch_chunks
        ]
        #ous utilisons upsert() et non add() pour que si tu relances le programme avec les mêmes identifiants, ChromaDB mettra à jour les éléments existants au lieu de créer des doublons
        collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=batch_embeddings.tolist(),
            metadatas=metadatas
        )

        print(
            f"Indexation : {min(end, len(chunks))}/{len(chunks)}"
        )


# ==========================================
# 6. Programme principal
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       INDEXING & STORAGE")
    print("===================================")

    try:

        chunks = load_chunks()

        embeddings = load_embeddings()

        collection = initialize_chroma()

        index_documents(
            collection,
            chunks,
            embeddings
        )

        print("\nNombre d'éléments dans ChromaDB :",
              collection.count())

        print("\nBase de données créée dans :", CHROMA_PATH)

        print("\nIndexation terminée avec succès.")

    except Exception as error:

        print("\nErreur pendant l'indexation :", error)

    print("\n===================================")
    print("          FIN DE L'INDEXATION")
    print("===================================")
