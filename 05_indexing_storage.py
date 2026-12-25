
import json
import numpy as np
import chromadb

from pathlib import Path


# ==========================================
# 1. CONFIGURATION
# ==========================================

CHUNKS_FILE = Path("data/processed/chunks.json")
EMBEDDINGS_FILE = Path("data/processed/embeddings.npy")

CHROMA_PATH = Path("data/chroma_db")

COLLECTION_NAME = "tourism_tunisia"


# ==========================================
# 2. CHARGER LES CHUNKS
# ==========================================

def load_chunks():

    if not CHUNKS_FILE.exists():
        raise FileNotFoundError("chunks.json introuvable.")

    with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    print("Nombre de chunks chargés :", len(chunks))

    return chunks


# ==========================================
# 3. CHARGER LES EMBEDDINGS
# ==========================================

def load_embeddings():

    if not EMBEDDINGS_FILE.exists():
        raise FileNotFoundError("embeddings.npy introuvable.")

    embeddings = np.load(EMBEDDINGS_FILE)

    print("Dimensions des embeddings :", embeddings.shape)

    return embeddings


# ==========================================
# 4. INITIALISER CHROMADB
# ==========================================

def initialize_chroma():

    CHROMA_PATH.mkdir(parents=True, exist_ok=True)

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    # Supprimer uniquement l'ancienne collection du projet
    try:
        client.delete_collection(name=COLLECTION_NAME)
        print("\nAncienne collection supprimée.")
    except Exception:
        print("\nAucune ancienne collection à supprimer.")

    # Créer une nouvelle collection vide
    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={
            "description": "Corpus touristique de la Tunisie",
            "corpus_pages": 25
        }
    )

    print("Nouvelle collection créée :", COLLECTION_NAME)

    return collection


# ==========================================
# 5. INDEXER LES DONNEES
# ==========================================

def index_documents(collection, chunks, embeddings):

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Le nombre de chunks ne correspond pas "
            "au nombre d'embeddings."
        )

    if len(chunks) == 0:
        raise ValueError("Aucun chunk disponible.")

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
                "page": int(chunk["page"]),
                "chunk_id": int(chunk["chunk_id"])
            }
            for chunk in batch_chunks
        ]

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
# 6. PROGRAMME PRINCIPAL
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       INDEXING & STORAGE")
    print("===================================")

    try:

        chunks = load_chunks()

        embeddings = load_embeddings()

        # Vérifier les dimensions
        if embeddings.shape[1] != 384:
            raise ValueError(
                "Les embeddings doivent avoir 384 dimensions."
            )

        # Créer une nouvelle collection
        collection = initialize_chroma()

        # Indexer les nouveaux chunks
        index_documents(
            collection,
            chunks,
            embeddings
        )

        # Vérification finale
        total = collection.count()

        print("\n===================================")
        print("       VERIFICATION FINALE")
        print("===================================")

        print("Nombre de chunks :", len(chunks))
        print("Nombre d'embeddings :", len(embeddings))
        print("Nombre d'éléments ChromaDB :", total)

        if total == len(chunks):

            print("\nSUCCES : les données sont correctement indexées.")

        else:

            print("\nERREUR : le nombre d'éléments est incorrect.")

        print("\nBase de données :", CHROMA_PATH)

    except Exception as error:

        print("\nErreur pendant l'indexation :", error)

    print("\n===================================")
    print("          FIN DE L'INDEXATION")
    print("===================================")
