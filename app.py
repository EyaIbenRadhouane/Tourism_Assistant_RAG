
import streamlit as st

from agent import ask_agent


# ==========================================
# 1. Configuration Streamlit
# ==========================================

st.set_page_config(
    page_title="Tourism AI Agent",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Tourism AI Agent")

st.write(
    "Votre assistant intelligent pour explorer le tourisme "
    "en Tunisie grâce à SQL, aux documents et à la recherche Web."
)


# ==========================================
# 2. Initialisation de l'historique
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []


# ==========================================
# 3. Fonction d'affichage des outils
# ==========================================

TOOL_LABELS = {
    "sql_retrieval": "🗄️ SQL Retrieval",
    "document_retrieval": "📚 Document Retrieval",
    "web_search": "🌐 Web Search"
}


def display_tool_results(tool_results):

    if not tool_results:
        return

    with st.expander("🔎 Détails des recherches effectuées"):

        for index, item in enumerate(tool_results, start=1):

            tool_name = item.get("tool", "Outil inconnu")

            result = item.get("result", {})

            label = TOOL_LABELS.get(
                tool_name,
                tool_name
            )

            st.markdown(f"### {index}. {label}")

            # ----------------------------------
            # Résultats documentaires
            # ----------------------------------

            if tool_name == "document_retrieval":

                for document in result.get("results", []):

                    st.write(
                        "**Source :**",
                        document.get("source", "Non précisée")
                    )

                    st.write(
                        "**Page :**",
                        document.get("page", "Non précisée")
                    )

                    st.write(
                        document.get("content", "")
                    )

                    st.divider()

            # ----------------------------------
            # Résultats SQL
            # ----------------------------------

            elif tool_name == "sql_retrieval":

                st.write("**Requête SQL générée :**")

                st.code(
                    result.get("sql_query", ""),
                    language="sql"
                )

                rows = result.get("results", [])

                if rows:
                    st.dataframe(
                        rows,
                        use_container_width=True
                    )
                else:
                    st.info("Aucun résultat SQL.")

            # ----------------------------------
            # Résultats Web
            # ----------------------------------

            elif tool_name == "web_search":

                for web_result in result.get("results", []):

                    st.markdown(
                        f"**{web_result.get('title', 'Sans titre')}**"
                    )

                    st.write(
                        web_result.get("content", "")
                    )

                    url = web_result.get("url", "")

                    if url:
                        st.markdown(f"[Consulter la source]({url})")

                    st.divider()

            else:

                st.json(result)


# ==========================================
# 4. Afficher l'historique
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            tools_used = message.get("tools_used", [])

            if tools_used:

                st.markdown("**Outils utilisés :**")

                for tool in tools_used:

                    st.write(
                        TOOL_LABELS.get(tool, tool)
                    )

            display_tool_results(
                message.get("tool_results", [])
            )


# ==========================================
# 5. Zone de saisie
# ==========================================

question = st.chat_input(
    "Posez votre question sur le tourisme en Tunisie..."
)


# ==========================================
# 6. Traitement avec le Single Agent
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
                "🤖 L'agent analyse votre question et sélectionne les outils..."
            ):

                response = ask_agent(question)

            answer = response.get(
                "answer",
                "Aucune réponse n'a été générée."
            )

            tools_used = response.get(
                "tools_used",
                []
            )

            tool_results = response.get(
                "tool_results",
                []
            )

            # Afficher la réponse
            st.markdown(answer)

            # Afficher les outils utilisés
            if tools_used:

                st.markdown("**🛠️ Outils utilisés :**")

                for tool in tools_used:

                    st.write(
                        TOOL_LABELS.get(tool, tool)
                    )

            # Afficher les détails des recherches
            display_tool_results(tool_results)

            # Sauvegarder la réponse
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "tools_used": tools_used,
                "tool_results": tool_results
            })

        except Exception as error:

            error_message = (
                f"Une erreur technique est survenue : {error}"
            )

            st.error(error_message)


# ==========================================
# 7. Barre latérale
# ==========================================

with st.sidebar:

    st.header("🌍 Tourism AI Agent")

    st.write(
        "Assistant intelligent basé sur une architecture "
        "Single Agent avec trois outils spécialisés."
    )

    st.divider()

    st.subheader("Outils disponibles")

    st.write("🗄️ SQL Retrieval")

    st.write("📚 Document Retrieval")

    st.write("🌐 Web Search")

    st.divider()

    exchanges = sum(
        1
        for message in st.session_state.messages
        if message["role"] == "user"
    )

    st.metric(
        "Nombre de questions",
        exchanges
    )

    if st.button(
        "🗑️ Effacer l'historique",
        use_container_width=True
    ):

        st.session_state.messages = []

        st.rerun()
