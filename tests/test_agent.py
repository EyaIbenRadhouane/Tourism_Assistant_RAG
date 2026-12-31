
import json
import unittest

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import agent


# ==========================================
# 1. OUTILS DE SIMULATION
# ==========================================

class FakeMessage:

    def __init__(self, content=None, tool_calls=None):

        self.content = content
        self.tool_calls = tool_calls or []

    def model_dump(self, exclude_none=True):

        message = {
            "role": "assistant"
        }

        if self.content is not None:
            message["content"] = self.content

        if self.tool_calls:

            message["tool_calls"] = [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in self.tool_calls
            ]

        return message


def create_tool_call(tool_name, question, call_id="call_1"):

    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=tool_name,
            arguments=json.dumps(
                {"question": question},
                ensure_ascii=False
            )
        )
    )


def create_response(content=None, tool_calls=None):

    message = FakeMessage(
        content=content,
        tool_calls=tool_calls
    )

    return SimpleNamespace(
        choices=[
            SimpleNamespace(
                message=message
            )
        ]
    )


# ==========================================
# 2. TESTS DU SINGLE AGENT
# ==========================================

class TestTourismAgent(unittest.TestCase):

    def setUp(self):

        # Client Groq simulé

        self.mock_client = MagicMock()

        # Remplacement de l'initialisation Groq

        self.initialize_patch = patch(
            "agent.initialize_agent",
            return_value=self.mock_client
        )

        self.initialize_patch.start()

        self.addCleanup(
            self.initialize_patch.stop
        )

        # Simulation de l'exécution des outils

        self.execute_patch = patch(
            "agent.execute_tool",
            return_value={
                "status": "success",
                "results": [
                    {"name": "Résultat simulé"}
                ]
            }
        )

        self.mock_execute_tool = self.execute_patch.start()

        self.addCleanup(
            self.execute_patch.stop
        )

        # Simulation de la génération finale.
        # Aucun nouvel appel Groq ne sera effectué ici.

        self.final_answer_patch = patch(
            "agent.generate_final_answer",
            return_value="Réponse finale simulée."
        )

        self.mock_final_answer = (
            self.final_answer_patch.start()
        )

        self.addCleanup(
            self.final_answer_patch.stop
        )

    # --------------------------------------
    # Préparation des réponses Groq simulées
    # --------------------------------------

    def set_responses(self, responses):

        self.mock_client.chat.completions.create.side_effect = (
            responses
        )

    # ======================================
    # TEST 1 : SQL uniquement
    # ======================================

    def test_sql_only(self):

        responses = [

            create_response(
                tool_calls=[
                    create_tool_call(
                        "sql_retrieval",
                        "Quelles sont les destinations de la région Sud ?"
                    )
                ]
            ),

            create_response(
                content="Les résultats SQL sont suffisants."
            )

        ]

        self.set_responses(responses)

        result = agent.ask_agent(
            "Quelles sont les destinations de la région Sud ?"
        )

        self.assertEqual(
            result["tools_used"],
            ["sql_retrieval"]
        )

        self.assertEqual(
            len(result["tool_results"]),
            1
        )

        self.mock_execute_tool.assert_called_once_with(
            "sql_retrieval",
            {
                "question": (
                    "Quelles sont les destinations de la région Sud ?"
                )
            }
        )

        self.assertEqual(
            result["answer"],
            "Réponse finale simulée."
        )

        print("\nTEST SQL ONLY : OK")

    # ======================================
    # TEST 2 : DOCUMENT uniquement
    # ======================================

    def test_document_only(self):

        responses = [

            create_response(
                tool_calls=[
                    create_tool_call(
                        "document_retrieval",
                        "Quels sont les défis du tourisme tunisien ?"
                    )
                ]
            ),

            create_response(
                content="Les documents fournissent suffisamment d'informations."
            )

        ]

        self.set_responses(responses)

        result = agent.ask_agent(
            "Quels sont les défis du tourisme tunisien mentionnés dans les documents ?"
        )

        self.assertEqual(
            result["tools_used"],
            ["document_retrieval"]
        )

        self.assertEqual(
            len(result["tool_results"]),
            1
        )

        self.mock_execute_tool.assert_called_once()

        self.assertEqual(
            result["answer"],
            "Réponse finale simulée."
        )

        print("\nTEST DOCUMENT ONLY : OK")

    # ======================================
    # TEST 3 : WEB uniquement
    # ======================================

    def test_web_only(self):

        responses = [

            create_response(
                tool_calls=[
                    create_tool_call(
                        "web_search",
                        "Actualités récentes du tourisme tunisien"
                    )
                ]
            ),

            create_response(
                content="Les résultats Web sont suffisants."
            )

        ]

        self.set_responses(responses)

        result = agent.ask_agent(
            "Quelles sont les actualités récentes du tourisme tunisien ?"
        )

        self.assertEqual(
            result["tools_used"],
            ["web_search"]
        )

        self.assertEqual(
            len(result["tool_results"]),
            1
        )

        self.mock_execute_tool.assert_called_once_with(
            "web_search",
            {
                "question": "Actualités récentes du tourisme tunisien"
            }
        )

        self.assertEqual(
            result["answer"],
            "Réponse finale simulée."
        )

        print("\nTEST WEB ONLY : OK")

    # ======================================
    # TEST 4 : SQL + DOCUMENT
    # ======================================

    def test_sql_and_document(self):

        responses = [

            # Premier tour : SQL

            create_response(
                tool_calls=[
                    create_tool_call(
                        "sql_retrieval",
                        "Quelles sont les destinations du Sud ?",
                        "call_sql"
                    )
                ]
            ),

            # Deuxième tour : Document Retrieval

            create_response(
                tool_calls=[
                    create_tool_call(
                        "document_retrieval",
                        "Quel est l'intérêt touristique des destinations du Sud ?",
                        "call_document"
                    )
                ]
            ),

            # Troisième tour : fin de l'orchestration

            create_response(
                content="Les deux sources ont été analysées."
            )

        ]

        self.set_responses(responses)

        result = agent.ask_agent(
            "Quelles sont les destinations du Sud et que disent les documents sur leur intérêt touristique ?"
        )

        self.assertEqual(
            result["tools_used"],
            [
                "sql_retrieval",
                "document_retrieval"
            ]
        )

        self.assertEqual(
            len(result["tool_results"]),
            2
        )

        self.assertEqual(
            self.mock_execute_tool.call_count,
            2
        )

        self.assertEqual(
            result["answer"],
            "Réponse finale simulée."
        )

        print("\nTEST SQL + DOCUMENT : OK")

    # ======================================
    # TEST 5 : INTERDICTION DE REPETER UN OUTIL
    # ======================================

    def test_no_repeated_tool(self):

        responses = [

            # Premier tour : SQL

            create_response(
                tool_calls=[
                    create_tool_call(
                        "sql_retrieval",
                        "Quelles sont les destinations du Sud ?",
                        "call_sql_1"
                    )
                ]
            ),

            # Deuxième tour : le modèle demande SQL une deuxième fois

            create_response(
                tool_calls=[
                    create_tool_call(
                        "sql_retrieval",
                        "Donne encore les destinations du Sud.",
                        "call_sql_2"
                    )
                ]
            ),

            # Troisième tour : le modèle termine

            create_response(
                content="Je vais utiliser le résultat SQL précédent."
            )

        ]

        self.set_responses(responses)

        result = agent.ask_agent(
            "Quelles sont les destinations du Sud ?"
        )

        # SQL ne doit apparaître qu'une fois dans les outils exécutés.

        self.assertEqual(
            result["tools_used"],
            ["sql_retrieval"]
        )

        # Un seul résultat d'outil doit être enregistré.

        self.assertEqual(
            len(result["tool_results"]),
            1
        )

        # L'exécution réelle de SQL ne doit avoir lieu qu'une fois.

        self.mock_execute_tool.assert_called_once()

        self.assertEqual(
            result["answer"],
            "Réponse finale simulée."
        )

        print("\nTEST NO REPEATED TOOL : OK")


# ==========================================
# 3. EXECUTION DES TESTS
# ==========================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
