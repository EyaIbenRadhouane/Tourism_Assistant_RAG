
# ==========================================
# PROJET : TOURISM ASSISTANT RAG
# ETAPE 1 : LOADING
#1. Localiser le dossier des PDF.
#2. Rechercher les fichiers PDF.
#3. Ouvrir chaque document.
#4. Afficher son nom et son nombre de pages.
#5. Signaler les fichiers manquants ou illisibles.
# ==========================================

import fitz  # Importe Bibliothèque PyMuPDF
from pathlib import Path

# 1. Définir le chemin du dossier contenant les PDF
DATA_PATH = Path("data/raw")

# 2. Vérifier que le dossier existe
if not DATA_PATH.exists():
    print("Erreur : le dossier data/raw est introuvable.")
else:

    # 3. Rechercher tous les fichiers PDF
    pdf_files = list(DATA_PATH.glob("*.pdf"))

    print("===================================")
    print("   CHARGEMENT DES DOCUMENTS PDF")
    print("===================================")

    # 4. Vérifier si des PDF existent
    if len(pdf_files) == 0:
        print("Aucun fichier PDF trouvé.")

    else:

        # 5. Parcourir les documents
        for pdf_path in pdf_files:

            try:
                # Ouvrir le document PDF
                document = fitz.open(pdf_path)

                # Vérifier si le PDF est protégé
                if document.needs_pass:
                    print(f"PDF protégé : {pdf_path.name}")
                    document.close()
                    continue

                # Afficher les informations
                print("\nDocument :", pdf_path.name)
                print("Nombre de pages :", len(document))

                # Fermer le document
                document.close()

            except Exception as error:
                print("\nErreur avec :", pdf_path.name)
                print("Détail :", error)

    print("\n===================================")
    print("       FIN DU CHARGEMENT")
    print("===================================")
