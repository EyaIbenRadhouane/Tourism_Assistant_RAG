
import json
import re
from pathlib import Path

# ==========================================
# 1. CHEMIN DU FICHIER
# ==========================================

INPUT_FILE = Path("data/processed/documents.json")

# ==========================================
# 2. MOTS-CLES LIES AU TOURISME
# ==========================================

keywords = [
    "tourisme",
    "touristique",
    "touristiques",
    "destination",
    "destinations",
    "balnéaire",
    "écotourisme",
    "tourisme durable",
    "hôtel",
    "hôtellerie",
    "hébergement",
    "voyage",
    "visiteur",
    "visiteurs",
    "patrimoine",
    "culturel",
    "culturelle",
    "sahara",
    "oasis",
    "oasis",
    "djerba",
    "tozeur",
    "tabarka",
    "sousse",
    "zarzis",
    "médina",
    "artisanat",
    "plage",
    "plages",
    "écologique",
    "environnement",
    "développement durable",
    "tourism",
    "destination",
    "travel",
    "hotel",
    "visitor",
    "sustainable tourism",
    "heritage"
]

# ==========================================
# 3. CHARGEMENT DES DOCUMENTS
# ==========================================

print("===================================")
print("          AUDIT DU CORPUS")
print("===================================")

if not INPUT_FILE.exists():
    print(f"Erreur : fichier introuvable : {INPUT_FILE}")
    raise SystemExit

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    documents = json.load(file)

print(f"\nNombre de pages extraites : {len(documents)}")

# ==========================================
# 4. ANALYSE ET SCORING DES PAGES
# ==========================================

candidates = []

for document in documents:

    text = document.get("text", "").lower()

    score = 0
    matched_keywords = []

    for keyword in keywords:

        # Compter les occurrences du mot-clé
        occurrences = len(
            re.findall(
                r"\b" + re.escape(keyword.lower()) + r"\b",
                text
            )
        )

        if occurrences > 0:
            score += min(occurrences, 3)
            matched_keywords.append(keyword)

    # Garder les pages avec au moins 2 mots-clés différents
    if len(matched_keywords) >= 2:

        candidates.append({
            "source": document.get("source", "Inconnue"),
            "page": document.get("page", "Inconnue"),
            "score": score,
            "keywords": matched_keywords,
            "text": document.get("text", "")
        })

# Trier les pages par score décroissant
candidates = sorted(
    candidates,
    key=lambda item: item["score"],
    reverse=True
)

# ==========================================
# 5. AFFICHER LES 40 MEILLEURES PAGES
# ==========================================

print(f"\nNombre de pages candidates : {len(candidates)}")

print("\nTOP 40 DES PAGES À EXAMINER")
print("-----------------------------------")

for index, item in enumerate(candidates[:40], start=1):

    print(f"\nPage candidate {index}")
    print(f"Source : {item['source']}")
    print(f"Page originale : {item['page']}")
    print(f"Score : {item['score']}")
    print(f"Mots-clés : {', '.join(item['keywords'])}")

# ==========================================
# 6. RÉPARTITION PAR DOCUMENT
# ==========================================

print("\n===================================")
print("       RÉPARTITION PAR DOCUMENT")
print("===================================")

sources = sorted(set(
    document.get("source", "Inconnue")
    for document in documents
))

for source in sources:

    pages = [
        item for item in candidates
        if item["source"] == source
    ]

    print(f"\n{source} : {len(pages)} pages candidates")

    for item in pages[:5]:
        print(
            f"Page {item['page']} - "
            f"Score : {item['score']}"
        )

# ==========================================
# 7. AFFICHER LE CONTENU GIZ ET BCT
# ==========================================

print("\n===================================")
print("    CONTENU DES PAGES GIZ ET BCT")
print("===================================")

for item in candidates:

    if item["source"] in [
        "document_02_giz.pdf",
        "document_03_bct.pdf"
    ]:

        print(f"\nSource : {item['source']}")
        print(f"Page : {item['page']}")
        print(f"Score : {item['score']}")

        print("\nExtrait :")
        print(item["text"][:1200])

        print("\n-----------------------------------")

# ==========================================
# 8. FIN DE L'AUDIT
# ==========================================

print("\n===================================")
print("          FIN DE L'AUDIT")
print("===================================")
