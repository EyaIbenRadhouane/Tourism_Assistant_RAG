
import json
import numpy as np

from pathlib import Path
from sentence_transformers import SentenceTransformer


# ==========================================
# 1. Configuration
# ==========================================

INPUT_FILE = Path("data/processed/chunks.json")
OUTPUT_FILE = Path("data/processed/embeddings.npy")

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"


# ==========================================
# 2. Charger les chunks
# ==========================================

def load_chunks():

    if not INPUT_FILE.exists():
        print("Erreur : chunks.json introuvable.")
        return []

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    return chunks


# ==========================================
# 3. Générer les embeddings
# ==========================================

def generate_embeddings(chunks):

    print("\nChargement du modèle :", MODEL_NAME)

    # Charger le modèle multilingue
    model = SentenceTransformer(MODEL_NAME)

    # Récupérer les textes des chunks
    texts = [chunk["text"] for chunk in chunks]

    print("\nGénération des embeddings...")

    # Transformer les textes en vecteurs numériques
    embeddings = model.encode(
        texts,
        batch_size=32, #le modèle traite les textes par groupes de 32
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True #normalise les vecteurs pour faciliter les comparaisons de similarité
    )

    return embeddings


# ==========================================
# 4. Enregistrer les embeddings
# ==========================================

def save_embeddings(embeddings):

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    np.save(OUTPUT_FILE, embeddings)

    print("\nEmbeddings enregistrés dans :", OUTPUT_FILE)


# ==========================================
# 5. Programme principal
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       GENERATION DES EMBEDDINGS")
    print("===================================")

    chunks = load_chunks()

    if chunks:

        print("\nNombre de chunks :", len(chunks))

        embeddings = generate_embeddings(chunks)

        save_embeddings(embeddings)

        print("\nDimensions des embeddings :", embeddings.shape)
        print("Dimensions d'un vecteur :", embeddings.shape[1])

        print("\nExemple des 10 premières valeurs :")
        print(embeddings[0][:10])

    else:
        print("\nAucun chunk disponible.")

    print("\n===================================")
    print("       FIN DES EMBEDDINGS")
    print("===================================")
