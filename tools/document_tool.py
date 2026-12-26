
import sys
from pathlib import Path

# Ajouter le dossier principal du projet au chemin Python
BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from retrieval import (
    load_model,
    connect_chroma,
    search_documents
)


# ==========================================
# 1. INITIALISATION DU RETRIEVAL
# ==========================================

_model = None
_collection = None


def initialize_document_retrieval():

    global _model, _collection

    if _model is None:
        print("Chargement du modèle d'embedding...")
        _model = load_model()

    if _collection is None:
        print("Connexion à ChromaDB...")
        _collection = connect_chroma()

    return _model, _collection


# ==========================================
# 2. RECHERCHE DOCUMENTAIRE
# ==========================================

def document_retrieval(question: str):

    if not question or not question.strip():
        raise ValueError("La question ne peut pas être vide.")

    model, collection = initialize_document_retrieval()

    results = search_documents(
        question,
        model,
        collection
    )

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    retrieved_documents = []

    for document, metadata, distance in zip(
        documents,
        metadatas,
        distances
    ):

        retrieved_documents.append({
            "content": document,
            "source": metadata.get("source", "Source inconnue"),
            "page": metadata.get("page", "Page inconnue"),
            "distance": round(float(distance), 4)
        })

    return {
        "question": question,
        "tool": "document_retrieval",
        "results": retrieved_documents,
        "result_count": len(retrieved_documents)
    }


# ==========================================
# 3. TEST MANUEL
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       DOCUMENT RETRIEVAL TOOL")
    print("===================================")

    question = input("\nVotre question : ")

    try:

        response = document_retrieval(question)

        print("\nNombre de documents récupérés :",
              response["result_count"])

        for index, document in enumerate(
            response["results"],
            start=1
        ):

            print(f"\nDocument {index}")
            print("------------------------------")
            print("Source :", document["source"])
            print("Page :", document["page"])
            print("Distance :", document["distance"])
            print("Contenu :", document["content"][:500])

    except Exception as error:

        print("\nErreur :", error)
