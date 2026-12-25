
import streamlit as st

from retrieval import (
    load_model,
    connect_chroma,
    search_documents
)

from answer_generation import (
    initialize_groq,
    build_context,
    generate_answer
)


# ==========================================
# 1. Configuration de Streamlit
# ==========================================

st.set_page_config(
    page_title="Tourism Assistant RAG",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Tourism Assistant RAG")

st.write(
    "Votre assistant intelligent pour découvrir "
    "le tourisme en Tunisie à partir de documents."
)


# ==========================================
# 2. Charger les ressources une seule fois
# ==========================================

@st.cache_resource
def load_resources():

    model = load_model()

    collection = connect_chroma()

    client = initialize_groq()

    return model, collection, client


# ==========================================
# 3. Initialiser l'historique
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# ==========================================
# 4. Afficher l'historique
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# 5. Zone de saisie
# ==========================================

question = st.chat_input(
    "Posez votre question sur le tourisme en Tunisie..."
)


# ==========================================
# 6. Traitement de la question
# ==========================================

if question:

    # Afficher la question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)

    # Générer la réponse
    with st.chat_message("assistant"):

        try:

            with st.spinner(
                "Recherche des informations et génération de la réponse..."
            ):

                # Charger les ressources
                model, collection, client = load_resources()

                # Recherche sémantique
                results = search_documents(
                    question,
                    model,
                    collection
                )

                documents = results["documents"][0]

                if not documents:

                    answer = (
                        "Je n'ai trouvé aucun passage dans le "
                        "corpus documentaire pour répondre "
                        "à cette question."
                    )

                else:

                    # Construire le contexte
                    context = build_context(results)

                    # Générer la réponse
                    answer = generate_answer(
                        client,
                        question,
                        context
                    )

            # Afficher la réponse
            st.markdown(answer)

            # Enregistrer dans l'historique
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            # ==================================
            # 7. Sources documentaires
            # ==================================

            if documents:

                metadatas = results["metadatas"][0]

                with st.expander("📚 Sources documentaires"):

                    displayed_sources = set()

                    for metadata in metadatas:

                        source = metadata["source"]
                        page = metadata["page"]

                        source_key = (source, page)

                        if source_key not in displayed_sources:

                            st.write(
                                f"- **{source}** — Page {page}"
                            )

                            displayed_sources.add(source_key)

                # ==================================
                # 8. Diagnostic des chunks récupérés
                # ==================================

                with st.expander(
                    "🔎 Diagnostic : passages récupérés"
                ):

                    distances = results.get("distances", [[]])[0]

                    for index, (document, metadata) in enumerate(
                        zip(documents, metadatas),
                        start=1
                    ):

                        st.markdown(f"### Chunk {index}")

                        st.write(
                            "**Source :**",
                            metadata["source"]
                        )

                        st.write(
                            "**Page :**",
                            metadata["page"]
                        )

                        if index <= len(distances):

                            st.write(
                                "**Distance :**",
                                round(distances[index - 1], 4)
                            )

                        st.write(document)

                        st.divider()

        except Exception as error:

            answer = (
                "Une erreur est survenue pendant le traitement "
                "de votre question. Veuillez vérifier la "
                "configuration du système."
            )

            st.error(f"Erreur technique : {error}")

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })


# ==========================================
# 9. Barre latérale
# ==========================================

with st.sidebar:

    st.header("À propos")

    st.write(
        "Tourism Assistant RAG est un assistant "
        "basé sur une architecture Retrieval-Augmented Generation."
    )

    st.write("**Domaine :** Tourisme en Tunisie")

    st.write("**Recherche :** ChromaDB + Sentence Transformers")

    st.write("**Génération :** Groq API")

    st.divider()

    st.write(
        f"**Nombre d'échanges :** "
        f"{len(st.session_state.messages) // 2}"
    )

    if st.button("Effacer l'historique"):

        st.session_state.messages = []

        st.rerun()
