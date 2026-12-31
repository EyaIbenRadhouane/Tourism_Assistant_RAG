
import os
from dotenv import load_dotenv
from tavily import TavilyClient


# ==========================================
# 1. Configuration
# ==========================================

load_dotenv()

API_KEY = os.getenv("TAVILY_API_KEY")


# ==========================================
# 2. Initialisation de Tavily
# ==========================================

def initialize_web_search():

    if not API_KEY:
        raise ValueError(
            "TAVILY_API_KEY introuvable dans le fichier .env"
        )

    client = TavilyClient(api_key=API_KEY)

    return client


# ==========================================
# 3. Recherche web
# ==========================================

def web_search(question, max_results=5):

    if not question or not question.strip():
        raise ValueError("La question ne doit pas être vide.")

    client = initialize_web_search()

    response = client.search(
        query=question,
        search_depth="basic",
        max_results=max_results,
        include_answer=False,
        include_raw_content=False
    )

    results = []

    for item in response.get("results", []):

        results.append({
            "title": item.get("title", ""),
            "url": item.get("url", ""),
            "content": item.get("content", ""),
            "score": item.get("score", 0)
        })

    return {
        "question": question,
        "tool": "web_search",
        "result_count": len(results),
        "results": results
    }


# ==========================================
# 4. Test indépendant
# ==========================================

if __name__ == "__main__":

    question = (
        "Quelles sont les principales attractions "
        "touristiques à visiter en Tunisie ?"
    )

    print("\n===================================")
    print("       TEST WEB SEARCH")
    print("===================================\n")

    try:

        response = web_search(question)

        print("Question :", response["question"])
        print("Nombre de résultats :", response["result_count"])

        for index, result in enumerate(response["results"], start=1):

            print(f"\n--- Résultat {index} ---")
            print("Titre :", result["title"])
            print("URL :", result["url"])
            print("Contenu :", result["content"])
            print("Score :", result["score"])

    except Exception as error:

        print("Erreur lors de la recherche :", error)
