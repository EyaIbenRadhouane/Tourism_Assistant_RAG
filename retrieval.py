
import chromadb

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. Configuration
# ==========================================

CHROMA_PATH = Path("data/chroma_db")

COLLECTION_NAME = "tourism_tunisia"

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

TOP_K = 5


# ==========================================
# 2. Charger le modèle d'embedding
# ==========================================

def load_model():

    print("Chargement du modèle...")

    model = SentenceTransformer(MODEL_NAME)

    return model


# ==========================================
# 3. Connecter ChromaDB
# ==========================================

def connect_chroma():

    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH)
    )

    collection = client.get_collection(
        name=COLLECTION_NAME
    )

    print("Collection chargée :", COLLECTION_NAME)
    print("Nombre de chunks :", collection.count())

    return collection


# ==========================================
# 4. Rechercher les chunks pertinents
# ==========================================

def search_documents(question, model, collection):

    # Transformer la question en embedding
    question_embedding = model.encode(
        [question],
        normalize_embeddings=True
    )

    # Rechercher les meilleurs résultats
    results = collection.query(
        query_embeddings=question_embedding.tolist(),
        n_results=TOP_K
    )

    return results


# ==========================================
# 5. Afficher les résultats
# ==========================================

def display_results(results):

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    print("\n===================================")
    print("       RESULTATS DE RECHERCHE")
    print("===================================")

    for index, (document, metadata, distance) in enumerate(
        zip(documents, metadatas, distances),
        start=1
    ):

        print(f"\nRésultat {index}")
        print("------------------------------")

        print("Source :", metadata["source"])
        print("Page :", metadata["page"])
        print("Distance :", round(distance, 4))
        print("Texte :", document[:500])


# ==========================================
# 6. Programme principal
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       RETRIEVAL TOP-K")
    print("===================================")

    try:

        model = load_model()

        collection = connect_chroma()

        question = input(
            "\nPosez votre question sur le tourisme en Tunisie : "
        )

        if question.strip():

            results = search_documents(
                question,
                model,
                collection
            )

            display_results(results)

        else:
            print("Veuillez saisir une question.")

    except Exception as error:

        print("\nErreur pendant la recherche :", error)

    print("\n===================================")
    print("       FIN DU RETRIEVAL")
    print("===================================")
