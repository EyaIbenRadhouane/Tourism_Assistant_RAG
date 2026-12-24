
import fitz
import json
import re
from pathlib import Path

# ==========================================
# 1. Définir les dossiers du projet
# ==========================================

DATA_PATH = Path("data/raw")
OUTPUT_PATH = Path("data/processed")
OUTPUT_FILE = OUTPUT_PATH / "documents.json"


# ==========================================
# 2. Fonction de nettoyage du texte
# ==========================================

def clean_text(text):

    # Remplacer les espaces et retours à la ligne multiples
    text = re.sub(r"\s+", " ", text)

    # Supprimer les espaces au début et à la fin
    text = text.strip()

    return text


# ==========================================
# 3. Extraire le texte des fichiers PDF
# ==========================================

def extract_documents():

    documents = []

    pdf_files = sorted(DATA_PATH.glob("*.pdf"))

    if not pdf_files:
        print("Aucun fichier PDF trouvé.")
        return documents

    for pdf_path in pdf_files:

        print("\nTraitement du document :", pdf_path.name)

        try:
            pdf = fitz.open(pdf_path)

            for page_number, page in enumerate(pdf, start=1):

                # Extraire le texte de la page
                raw_text = page.get_text()

                # Nettoyer le texte
                cleaned_text = clean_text(raw_text)

                # Ignorer les pages sans texte exploitable
                if cleaned_text:

                    documents.append({
                        "source": pdf_path.name,
                        "page": page_number,
                        "text": cleaned_text
                    })

            pdf.close()

        except Exception as error:
            print("Erreur :", error)

    return documents


# ==========================================
# 4. Enregistrer les résultats
# ==========================================

def save_documents(documents):

    OUTPUT_PATH.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

        json.dump(
            documents,
            file,
            ensure_ascii=False,
            indent=4
        )

    print("\nFichier enregistré :", OUTPUT_FILE)


# ==========================================
# 5. Programme principal
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("   EXTRACTION ET NETTOYAGE DU TEXTE")
    print("===================================")

    documents = extract_documents()

    if documents:

        save_documents(documents)

        print("\nNombre de pages avec texte :", len(documents))

        print("\nExemple de texte extrait :")
        print(documents[0]["text"][:500])

    else:
        print("\nAucun texte exploitable trouvé.")

    print("\n===================================")
    print("       FIN DU PREPROCESSING")
    print("===================================")
