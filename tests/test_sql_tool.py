
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from tools.sql_tool import sql_retrieval


questions = [
    "Quelles sont les destinations touristiques du Sud ?",
    "Combien de destinations existe-t-il dans chaque région ?",
    "Quelles activités sont disponibles à Tozeur ?",
    "Quelles sont les destinations de tourisme culturel ?"
]

for question in questions:

    print("\n" + "=" * 60)
    print("QUESTION :", question)

    try:
        result = sql_retrieval(question)

        print("\nREQUETE SQL :")
        print(result["sql_query"])

        print("\nRESULTATS :")
        for row in result["results"]:
            print(row)

        print("\nNombre de résultats :", result["row_count"])

    except Exception as error:
        print("Erreur :", error)
