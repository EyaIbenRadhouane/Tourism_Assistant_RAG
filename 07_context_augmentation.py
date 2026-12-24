
from retrieval import load_model, connect_chroma, search_documents


# ==========================================
# 1. Construire le contexte
# ==========================================

def build_context(results):

    documents = results["documents"][0]
    metadatas = results["metadatas"][0]
    distances = results["distances"][0]

    context_parts = []

    for index, (document, metadata, distance) in enumerate(
        zip(documents, metadatas, distances),
        start=1
    ):

        # Ajouter le texte et ses références
        passage = f"""
Passage {index}
Source : {metadata['source']}
Page : {metadata['page']}
Distance : {distance:.4f}

Contenu :
{document}
"""

        context_parts.append(passage)

    # Regrouper tous les passages
    context = "\n".join(context_parts)

    return context


# ==========================================
# 2. Construire le prompt augmenté
# ==========================================

def build_augmented_prompt(question, context):

    prompt = f"""
Tu es un assistant spécialisé dans le tourisme en Tunisie.

Réponds à la question en utilisant uniquement
les informations du contexte fourni.

Si le contexte ne contient pas suffisamment
d'informations, indique clairement que les
informations sont insuffisantes.

Cite les sources et les numéros de pages
utilisés dans ta réponse.

QUESTION :
{question}

CONTEXTE DOCUMENTAIRE :
{context}

INSTRUCTION :
Prépare une réponse fondée sur le contexte
documentaire et mentionne les sources.
"""

    return prompt


# ==========================================
# 3. Programme principal
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       CONTEXT AUGMENTATION")
    print("===================================")

    try:

        # Charger le modèle et ChromaDB
        model = load_model()
        collection = connect_chroma()

        # Saisir une question
        question = input(
            "\nPosez votre question sur le tourisme en Tunisie : "
        )

        if question.strip():

            # Récupérer les chunks pertinents
            results = search_documents(
                question,
                model,
                collection
            )

            # Construire le contexte
            context = build_context(results) # build_context rassemble les passages et leurs références.

            # Construire le prompt augmenté
            augmented_prompt = build_augmented_prompt( #build_augmented_prompt() prépare les instructions et ajoute la question ainsi que le contexte.
                question,
                context
            )

            print("\n===================================")
            print("       CONTEXTE CONSTRUIT")
            print("===================================")

            print(context)

            print("\n===================================")
            print("       PROMPT AUGMENTE")
            print("===================================")

            print(augmented_prompt)

            print("\nContexte et prompt construits avec succès.")

        else:
            print("Veuillez saisir une question.")

    except Exception as error:

        print("\nErreur pendant la construction du contexte :", error)

    print("\n===================================")
    print("       FIN DU CONTEXT AUGMENTATION")
    print("===================================")
