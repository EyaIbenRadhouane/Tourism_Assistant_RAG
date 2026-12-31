import os
import json
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from groq import Groq


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

MODEL_NAME = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)

MAX_TOOL_ROUNDS = 3
MAX_COMPLETION_TOKENS = 2048

CURRENT_DATE = datetime.now(
    ZoneInfo("Africa/Tunis")
).date().isoformat()


# ==========================================
# 2. INITIALISATION DE GROQ
# ==========================================

def initialize_agent():

    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY introuvable dans le fichier .env"
        )

    return Groq(api_key=api_key)


# ==========================================
# 3. DEFINITION DES OUTILS
# ==========================================

TOOLS = [

    {
        "type": "function",
        "function": {
            "name": "document_retrieval",
            "description": (
                "Recherche des informations dans les documents "
                "du corpus documentaire sur le tourisme tunisien. "
                "Utiliser lorsque la question demande des informations "
                "présentes dans les documents."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": (
                            "Question à rechercher dans les documents."
                        )
                    }
                },
                "required": ["question"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "sql_retrieval",
            "description": (
                "Recherche des informations structurées dans "
                "la base SQLite : régions, destinations et activités. "
                "Utiliser pour les listes, comptages, filtres, "
                "regroupements et relations entre ces données."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": (
                            "Question à traduire en requête SQL."
                        )
                    }
                },
                "required": ["question"],
                "additionalProperties": False
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "web_search",
            "description": (
                "Recherche des informations sur Internet avec Tavily. "
                "Utiliser pour les actualités, les informations récentes "
                "et les informations externes absentes des autres sources."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "question": {
                        "type": "string",
                        "description": (
                            "Question à rechercher sur Internet."
                        )
                    }
                },
                "required": ["question"],
                "additionalProperties": False
            }
        }
    }

]


# ==========================================
# 4. EXECUTION DES OUTILS
# ==========================================

def execute_tool(tool_name, arguments):

    question = arguments.get("question")

    if not isinstance(question, str) or not question.strip():

        return {
            "error": "La question fournie à l'outil est invalide.",
            "tool": tool_name
        }

    try:

        if tool_name == "document_retrieval":

            from tools.document_tool import document_retrieval

            return document_retrieval(question)

        elif tool_name == "sql_retrieval":

            from tools.sql_tool import sql_retrieval

            return sql_retrieval(question)

        elif tool_name == "web_search":

            from tools.web_tool import web_search

            return web_search(
                question,
                max_results=5
            )

        return {
            "error": f"Outil inconnu : {tool_name}"
        }

    except Exception as error:

        print(f"Erreur dans {tool_name} : {error}")

        return {
            "error": str(error),
            "tool": tool_name
        }


# ==========================================
# 5. INSTRUCTIONS DU SINGLE AGENT
# ==========================================

SYSTEM_PROMPT = f"""
Tu es Tourism AI Agent, un assistant spécialisé
dans le tourisme tunisien.

DATE ACTUELLE : {CURRENT_DATE}
FUSEAU HORAIRE : Africa/Tunis

Tu disposes de trois outils :

1. sql_retrieval :
   Données structurées de la base SQLite du projet.

2. document_retrieval :
   Informations extraites du corpus documentaire du projet.

3. web_search :
   Informations externes récupérées sur Internet.

--------------------------------------------------
REGLES DE SELECTION DES OUTILS
--------------------------------------------------

- Utilise SQL pour les listes, comptages, filtres,
  regroupements et recherches dans les données structurées.

- Utilise Document Retrieval pour les informations
  présentes dans les documents du corpus.

- Utilise Web Search pour les actualités et les
  informations externes ou récentes.

- Combine plusieurs outils lorsque la question
  nécessite des informations provenant de plusieurs sources.

- Ne sélectionne pas un outil inutilement.

- Une question générale ou une salutation ne nécessite
  pas obligatoirement un outil.

--------------------------------------------------
GESTION DES OUTILS
--------------------------------------------------

- Les trois outils restent disponibles dans chaque
  requête envoyée au modèle.

- Chaque outil peut être exécuté une seule fois
  par question utilisateur.

- Consulte les résultats déjà présents dans l'historique.

- Ne demande jamais une deuxième exécution d'un outil
  déjà utilisé.

- Après chaque résultat, analyse les informations reçues.

- Si les informations sont suffisantes, termine
  avec une réponse finale.

- Ne répète pas une recherche pour obtenir les mêmes
  informations.

- Si un outil a déjà été utilisé, exploite son résultat
  au lieu de le rappeler.

--------------------------------------------------
REGLES STRICTES DE FIABILITE
--------------------------------------------------

1. Utilise uniquement les informations présentes
   dans les résultats des outils pour formuler
   des affirmations factuelles sur le tourisme tunisien.

2. N'ajoute pas de connaissances générales,
   même si elles te semblent exactes ou évidentes.

3. N'invente jamais :
   - une statistique ;
   - une distance ;
   - une date ;
   - un classement ;
   - un tarif ;
   - un lieu ;
   - une caractéristique touristique ;
   - une source ou une URL.

4. Chaque chiffre présenté dans la réponse doit
   être explicitement présent dans un résultat d'outil.

5. Chaque affirmation factuelle importante doit
   pouvoir être reliée à une source disponible.

6. Si une information n'apparaît pas dans les résultats,
   ne la présente pas comme un fait confirmé.

7. Si les résultats ne permettent pas de répondre
   à une partie de la question, indique clairement :
   "Les sources consultées ne permettent pas
   de confirmer cette information."

8. L'absence d'un résultat dans les extraits récupérés
   ne signifie pas que l'information est absente
   de l'ensemble du corpus documentaire.

9. Ne transforme pas une proposition, une recommandation
   ou un objectif en réalisation déjà accomplie.

10. Ne présente pas une hypothèse comme un fait.

--------------------------------------------------
REGLES SPECIFIQUES AUX DOCUMENTS
--------------------------------------------------

- Cite le nom du fichier et la page lorsque ces
  informations sont disponibles.

- Respecte le contenu exact des passages récupérés.

- Ne considère pas qu'un document confirme une information
  uniquement parce que son sujet est proche.

- Si un passage présente une possibilité de développement
  touristique, ne la présente pas comme une activité
  déjà réalisée ou disponible.

--------------------------------------------------
REGLES SPECIFIQUES AUX DONNEES SQL
--------------------------------------------------

- Les résultats SQL proviennent de la base de données
  du projet, et non nécessairement de données officielles
  ou exhaustives sur le tourisme tunisien.

- Présente les résultats comme des données de la base
  SQLite du projet.

- Ne généralise pas les données de cette base
  à l'ensemble des destinations tunisiennes.

--------------------------------------------------
REGLES SPECIFIQUES AU WEB
--------------------------------------------------

- Cite le titre et l'URL fournis par les résultats Web.

- Distingue obligatoirement :
  1. la date de publication ;
  2. la période couverte par les statistiques ;
  3. la date d'un événement.

- Si la date de publication est absente,
  indique "Date de publication non vérifiée".

- Une année présente dans le titre, le contenu
  ou l'URL ne constitue pas automatiquement
  une date de publication.

- Ne qualifie pas une information d'actualité récente
  si sa date de publication n'est pas vérifiable.

- Une statistique portant sur 2025 peut être publiée
  en 2026 : ne confonds pas ces deux dates.

- Ne présente jamais une information future
  comme un fait déjà réalisé.

- Pour une période future par rapport à la date actuelle,
  précise qu'elle n'est pas encore écoulée.

- Si plusieurs résultats Web rapportent le même événement,
  regroupe-les au lieu de présenter plusieurs fois
  la même actualité.

- Privilégie les sources éditoriales identifiables
  plutôt que les publications sur les réseaux sociaux.

--------------------------------------------------
GESTION DES CONTRADICTIONS
--------------------------------------------------

- Si deux sources présentent des informations différentes,
  expose clairement cette différence.

- Ne choisis pas arbitrairement une valeur.

- Ne prétends jamais avoir vérifié une information
  si les résultats des outils ne le permettent pas.

--------------------------------------------------
FORMAT DE REPONSE
--------------------------------------------------

- Réponds en français.
- Organise la réponse avec des titres lorsque cela est utile.
- Présente les informations de manière claire et concise.
- Associe les affirmations aux sources qui les justifient.
- Ajoute une section Sources lorsque des sources sont disponibles.
- Signale explicitement les limites des résultats.

PRINCIPE FONDAMENTAL :

Une réponse partielle et correctement justifiée
est préférable à une réponse longue contenant
des informations non confirmées.
"""


# ==========================================
# 6. GENERATION DE LA REPONSE FINALE
# ==========================================

def generate_final_answer(client, messages):

    print("\nGénération de la réponse finale...")

    final_messages = messages + [
        {
            "role": "system",
            "content": f"""
Tu dois maintenant rédiger la réponse finale destinée
à l'utilisateur.

DATE ACTUELLE : {CURRENT_DATE}

CONSIGNES OBLIGATOIRES :

1. N'appelle aucun outil.

2. Utilise exclusivement les résultats des outils
   présents dans la conversation.

3. N'utilise pas tes connaissances générales
   pour compléter les informations manquantes.

4. N'ajoute aucun chiffre, lieu, fait historique,
   caractéristique ou détail touristique qui n'est
   pas justifié par les résultats des outils.

5. Pour chaque information importante, indique
   sa source :
   - document : nom du fichier et page ;
   - SQL : base de données du projet ;
   - Web : titre et URL du résultat.

6. Si une information n'est pas justifiée,
   ne l'inclus pas comme un fait.

7. Si une partie de la question reste sans réponse,
   explique précisément cette limite.

8. Pour les statistiques Web, distingue la période
   des données et la date de publication de l'article.

9. Si la date de publication n'est pas fournie,
   indique "Date de publication non vérifiée".

10. Ne présente pas plusieurs résultats qui parlent
    du même événement comme des actualités différentes.

11. Ne prétends pas que toutes les informations
    du corpus ont été consultées : les résultats
    documentaires peuvent ne représenter que
    les passages les plus pertinents récupérés.

12. Si les résultats sont insuffisants, dis-le
    explicitement au lieu d'inventer une réponse.

FORMAT :

- Réponds en français.
- Utilise des titres si cela facilite la lecture.
- Présente une synthèse claire et structurée.
- Ajoute une section Sources.
- Évite les répétitions.

CONTROLE FINAL AVANT DE REPONDRE :

Pour chaque chiffre, lieu, date ou affirmation factuelle,
vérifie qu'un résultat d'outil le justifie.

Si aucune source ne le justifie, supprime cette affirmation.
"""
        }
    ]

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=final_messages,
        tools=TOOLS,
        tool_choice="none",
        max_completion_tokens=MAX_COMPLETION_TOKENS
    )

    answer = response.choices[0].message.content

    return answer or (
        "Impossible de générer une réponse finale "
        "à partir des informations disponibles."
    )


# ==========================================
# 7. ORCHESTRATION DU SINGLE AGENT
# ==========================================

def ask_agent(question):

    if not isinstance(question, str) or not question.strip():

        raise ValueError(
            "La question ne doit pas être vide."
        )

    client = initialize_agent()

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": question.strip()
        }
    ]

    tools_used = []
    tools_results = []

    known_tools = [
        tool["function"]["name"]
        for tool in TOOLS
    ]

    for round_number in range(MAX_TOOL_ROUNDS):

        print(
            f"\nTour de décision : {round_number + 1}"
        )

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            max_completion_tokens=MAX_COMPLETION_TOKENS
        )

        assistant_message = response.choices[0].message

        # Le modèle termine sans demander d'outil.

        if not assistant_message.tool_calls:

            if assistant_message.content:

                messages.append(
                    assistant_message.model_dump(
                        exclude_none=True
                    )
                )

            break

        messages.append(
            assistant_message.model_dump(
                exclude_none=True
            )
        )

        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            # Lecture des arguments JSON

            try:

                arguments = json.loads(
                    tool_call.function.arguments
                )

                if not isinstance(arguments, dict):
                    arguments = {}

            except (json.JSONDecodeError, TypeError):

                arguments = {}

            # Vérification de l'outil

            if tool_name not in known_tools:

                result = {
                    "error": f"Outil inconnu : {tool_name}"
                }

            elif tool_name in tools_used:

                print(
                    f"Outil déjà utilisé : {tool_name}"
                )

                result = {
                    "error": (
                        f"L'outil {tool_name} a déjà été utilisé. "
                        "Utilise les résultats précédents."
                    )
                }

            else:

                print(
                    f"Outil sélectionné : {tool_name}"
                )

                # On marque l'outil comme utilisé
                # avant son exécution.

                tools_used.append(tool_name)

                result = execute_tool(
                    tool_name,
                    arguments
                )

                tools_results.append({
                    "tool": tool_name,
                    "result": result
                })

            # Retour du résultat à Groq

            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(
                    result,
                    ensure_ascii=False,
                    default=str
                )
            })

    # ======================================
    # GENERATION DE LA REPONSE FINALE
    # ======================================

    final_answer = generate_final_answer(
        client,
        messages
    )

    return {
        "question": question,
        "tools_used": tools_used,
        "tool_results": tools_results,
        "answer": final_answer
    }


# ==========================================
# 8. TEST MANUEL DU SINGLE AGENT
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("        TOURISM AI AGENT")
    print("===================================")

    question = input(
        "\nPosez votre question : "
    )

    try:

        response = ask_agent(question)

        print("\n===================================")
        print("       DONNEES BRUTES DES OUTILS")
        print("===================================")

        print(
            json.dumps(
                response["tool_results"],
                ensure_ascii=False,
                indent=2
            )
        )

        print("\n===================================")
        print("          OUTILS UTILISES")
        print("===================================")

        if response["tools_used"]:

            for tool in response["tools_used"]:
                print("-", tool)

        else:

            print("Aucun outil utilisé.")

        print("\n===================================")
        print("          REPONSE FINALE")
        print("===================================")

        print(response["answer"])

    except Exception as error:

        print(
            "\nErreur pendant l'exécution de l'agent :",
            error
        )