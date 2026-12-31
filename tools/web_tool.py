
import os
import json
import re

from pathlib import Path
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo
from urllib.parse import urlparse

from dotenv import load_dotenv
from tavily import TavilyClient


# ==========================================
# 1. CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("TAVILY_API_KEY")

TIMEZONE = ZoneInfo("Africa/Tunis")

RECENT_KEYWORDS = [
    "actualité",
    "actualités",
    "actu",
    "récent",
    "récente",
    "récents",
    "récentes",
    "dernière nouvelle",
    "dernières nouvelles",
    "dernière actualité",
    "dernières actualités",
    "news",
    "aujourd'hui",
    "cette semaine",
    "ce mois",
]


# ==========================================
# 2. INITIALISATION
# ==========================================

def initialize_web_search():

    if not API_KEY:
        raise ValueError(
            "TAVILY_API_KEY introuvable dans le fichier .env"
        )

    return TavilyClient(api_key=API_KEY)


# ==========================================
# 3. DATE ACTUELLE
# ==========================================

def get_current_date():

    return datetime.now(TIMEZONE).date()


# ==========================================
# 4. DETECTION DES ACTUALITES
# ==========================================

def is_recent_query(question):

    question_lower = question.lower()

    return any(
        keyword in question_lower
        for keyword in RECENT_KEYWORDS
    )


# ==========================================
# 5. EXTRACTION D'UNE DATE DEPUIS L'URL
# ==========================================

def extract_url_date(url):

    if not url:
        return None

    try:
        path = urlparse(url).path

        # Formats acceptés :
        # /2026/12/28/
        # /2026-12-28/
        patterns = [
            r"/(20\d{2})/(\d{2})/(\d{2})(?:/|$)",
            r"/(20\d{2})-(\d{2})-(\d{2})(?:/|$)"
        ]

        for pattern in patterns:

            match = re.search(pattern, path)

            if match:

                year, month, day = map(
                    int,
                    match.groups()
                )

                candidate = date(year, month, day)

                return candidate.isoformat()

    except (ValueError, TypeError):
        pass

    return None


# ==========================================
# 6. VALIDATION DE LA DATE TAVILY
# ==========================================

def normalize_published_date(value):

    if not value or not isinstance(value, str):
        return None

    try:
        return date.fromisoformat(
            value[:10]
        ).isoformat()

    except ValueError:
        return None


# ==========================================
# 7. RECHERCHE WEB
# ==========================================

def web_search(question, max_results=5):

    if not isinstance(question, str) or not question.strip():
        raise ValueError(
            "La question ne doit pas être vide."
        )

    if max_results < 1:
        raise ValueError(
            "max_results doit être supérieur ou égal à 1."
        )

    client = initialize_web_search()

    today = get_current_date()

    recent_query = is_recent_query(question)

    search_parameters = {
        "query": question.strip(),
        "search_depth": "basic",
        "topic": "news" if recent_query else "general",
        "max_results": max_results,
        "include_answer": False,
        "include_raw_content": False,
        "include_published_date": True,
        "end_date": today.isoformat()
    }

    # Pour une actualité :
    # demander une période de recherche de 30 jours.
    # On conserve les résultats sans date détectée.
    if recent_query:

        start_date = today - timedelta(days=30)

        search_parameters.update({
            "start_date": start_date.isoformat()
        })

    response = client.search(**search_parameters)

    results = []

    for item in response.get("results", []):

        title = item.get("title") or ""
        url = item.get("url") or ""
        content = item.get("content") or ""

        # Date fournie par Tavily.
        published_date = normalize_published_date(
            item.get("published_date")
        )

        # Écarter une date future fournie par Tavily.
        if published_date:

            publication_day = date.fromisoformat(
                published_date
            )

            if publication_day > today:
                continue

            date_status = (
                "Date détectée par Tavily "
                "(non vérifiée indépendamment)"
            )

        else:

            # Date éventuellement présente dans l'URL.
            url_date_candidate = extract_url_date(url)

            if url_date_candidate:

                date_status = (
                    "Date présente dans l'URL "
                    "(non confirmée comme date de publication)"
                )

            else:

                date_status = (
                    "Date de publication indisponible"
                )

        # Extraire la date de l'URL même si Tavily
        # fournit déjà une date de publication.
        url_date_candidate = extract_url_date(url)

        results.append({
            "title": title,
            "url": url,
            "content": content,
            "score": item.get("score", 0),

            "published_date": published_date,
            "url_date_candidate": url_date_candidate,

            "date_status": date_status
        })

    return {
        "question": question,
        "tool": "web_search",
        "search_date": today.isoformat(),
        "recent_query": recent_query,
        "result_count": len(results),
        "results": results
    }


# ==========================================
# 8. TEST INDEPENDANT
# ==========================================

if __name__ == "__main__":

    print("===================================")
    print("       TEST WEB SEARCH")
    print("===================================")

    print(
        "\nDate de recherche :",
        get_current_date().isoformat()
    )

    question = input("\nPosez votre question : ")

    if not question.strip():

        print("La question ne doit pas être vide.")

    else:

        try:

            response = web_search(
                question,
                max_results=5
            )

            print("\n===================================")
            print("       RESULTATS TAVILY")
            print("===================================")

            print(json.dumps(
                response,
                ensure_ascii=False,
                indent=4,
                default=str
            ))

        except Exception as error:

            print(
                "\nErreur pendant la recherche :",
                error
            )
