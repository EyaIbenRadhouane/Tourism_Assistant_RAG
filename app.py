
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

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        try:

            with st.spinner(
                "Recherche des informations et génération de la réponse..."
            ):

                model, collection, client = load_resources()

                results = search_documents(
                    question,
                    model,
                    collection
                )

                documents = results["documents"][0]
                metadatas = results["metadatas"][0]

                if not documents:

                    answer = (
                        "Je n'ai trouvé aucun passage pertinent "
                        "dans le corpus documentaire."
                    )

                else:

                    context = build_context(results)

                    answer = generate_answer(
                        client,
                        question,
                        context
                    )

            st.markdown(answer)

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            # ==================================
            # 7. Sources documentaires
            # ==================================

            if documents:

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
                # 8. Diagnostic des chunks
                # ==================================

                with st.expander(
                    "🔎 Diagnostic : passages récupérés"
                ):

                    distances = results["distances"][0]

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

                        st.write(
                            "**Distance :**",
                            round(distances[index - 1], 4)
                        )

                        st.write(document)

                        st.divider()

        except Exception as error:

            st.error(
                f"Une erreur technique est survenue : {error}"
            )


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

    exchanges = sum(
        1 for message in st.session_state.messages
        if message["role"] == "user"
    )

    st.write(f"**Nombre d'échanges :** {exchanges}")

    if st.button("Effacer l'historique", use_container_width=True):

        st.session_state.messages = []

        st.rerun()
