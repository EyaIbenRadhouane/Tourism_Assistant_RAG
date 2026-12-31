
import unittest
import json

from types import SimpleNamespace
from unittest.mock import patch, MagicMock

import agent


# ==========================================
# 1. OUTILS POUR SIMULER LES REPONSES GROQ
# ==========================================

def create_tool_call(name, question, call_id="call_123"):

    return SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=name,
            arguments=json.dumps(
                {"question": question}
            )
        )
    )


def create_response(tool_calls=None, content=None):

    message = SimpleNamespace(
        tool_calls=tool_calls,
        content=content,
        model_dump=lambda exclude_none=True: {
            "role": "assistant",
            "content": content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in (tool_calls or [])
            ]
        }
    )

    return SimpleNamespace(
        choices=[
            SimpleNamespace(message=message)
        ]
    )


# ==========================================
# 2. TESTS DU SINGLE AGENT
# ==========================================

class TestTourismAgent(unittest.TestCase):

    def setUp(self):

        self.mock_client = MagicMock()

        self.initialize_patch = patch(
            "agent.initialize_agent",
            return_value=self.mock_client
        )

        self.mock_initialize = self.initialize_patch.start()

        self.addCleanup(self.initialize_patch.stop)

    def set_responses(self, responses):

        self.mock_client.chat.completions.create.side_effect = responses

    # --------------------------------------
    # TEST 1 : SQL uniquement
    # --------------------------------------

    @patch("agent.execute_tool")
    def test_sql_only(self, mock_execute):

        mock_execute.return_value = {
            "results": [
                {"nom_destination": "Tozeur"}
            ]
        }

        self.set_responses([
            create_response([
                create_tool_call(
                    "sql_retrieval",
                    "Destinations de la région Sud"
                )
            ]),
            create_response(
                content="La région Sud contient notamment Tozeur."
            )
        ])

        result = agent.ask_agent(
            "Quelles sont les destinations de la région Sud ?"
        )

        self.assertEqual(
            result["tools_used"],
            ["sql_retrieval"]
        )

        mock_execute.assert_called_once()

        print("\nTEST SQL : REUSSI")

    # --------------------------------------
    # TEST 2 : Document Retrieval uniquement
    # --------------------------------------

    @patch("agent.execute_tool")
    def test_document_only(self, mock_execute):

        mock_execute.return_value = {
            "results": [
                {
                    "content": "Le tourisme durable...",
                    "source": "document_01.pdf",
                    "page": 10
                }
            ]
        }

        self.set_responses([
            create_response([
                create_tool_call(
                    "document_retrieval",
                    "Défis du tourisme tunisien"
                )
            ]),
            create_response(
                content="Les documents évoquent le tourisme durable."
            )
        ])

        result = agent.ask_agent(
            "Quels sont les défis du tourisme tunisien mentionnés dans les documents ?"
        )

        self.assertEqual(
            result["tools_used"],
            ["document_retrieval"]
        )

        mock_execute.assert_called_once()

        print("\nTEST DOCUMENT : REUSSI")

    # --------------------------------------
    # TEST 3 : Web Search uniquement
    # --------------------------------------

    @patch("agent.execute_tool")
    def test_web_only(self, mock_execute):

        mock_execute.return_value = {
            "results": [
                {
                    "title": "Actualités tourisme",
                    "url": "https://example.com",
                    "content": "Informations touristiques"
                }
            ]
        }

        self.set_responses([
            create_response([
                create_tool_call(
                    "web_search",
                    "Actualités récentes tourisme Tunisie"
                )
            ]),
            create_response(
                content="Voici les actualités trouvées."
            )
        ])

        result = agent.ask_agent(
            "Quelles sont les actualités récentes du tourisme tunisien ?"
        )

        self.assertEqual(
            result["tools_used"],
            ["web_search"]
        )

        mock_execute.assert_called_once()

        print("\nTEST WEB : REUSSI")

    # --------------------------------------
    # TEST 4 : SQL + Document Retrieval
    # --------------------------------------

    @patch("agent.execute_tool")
    def test_sql_and_document(self, mock_execute):

        mock_execute.side_effect = [
            {
                "results": [
                    {"nom_destination": "Tozeur"}
                ]
            },
            {
                "results": [
                    {
                        "content": "Les oasis de Tozeur...",
                        "source": "document_01.pdf",
                        "page": 100
                    }
                ]
            }
        ]

        self.set_responses([
            create_response([
                create_tool_call(
                    "sql_retrieval",
                    "Destinations de la région Sud",
                    "call_sql"
                )
            ]),
            create_response([
                create_tool_call(
                    "document_retrieval",
                    "Intérêt touristique de Tozeur",
                    "call_document"
                )
            ]),
            create_response(
                content="Tozeur est une destination saharienne..."
            )
        ])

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
            mock_execute.call_count,
            2
        )

        print("\nTEST MULTI-OUTILS : REUSSI")

    # --------------------------------------
    # TEST 5 : Empêcher les appels répétés
    # --------------------------------------

    @patch("agent.execute_tool")
    def test_no_repeated_tool(self, mock_execute):

        mock_execute.return_value = {
            "results": []
        }

        self.set_responses([
            create_response([
                create_tool_call(
                    "sql_retrieval",
                    "Destinations du Sud",
                    "call_sql_1"
                )
            ]),
            create_response([
                create_tool_call(
                    "sql_retrieval",
                    "Destinations du Sud",
                    "call_sql_2"
                )
            ]),
            create_response(
                content="Réponse finale générée."
            )
        ])

        result = agent.ask_agent(
            "Quelles sont les destinations du Sud ?"
        )

        self.assertEqual(
            result["tools_used"],
            ["sql_retrieval"]
        )

        self.assertEqual(
            mock_execute.call_count,
            1
        )

        print("\nTEST ANTI-REPETITION : REUSSI")


# ==========================================
# 3. EXECUTION DES TESTS
# ==========================================

if __name__ == "__main__":

    unittest.main(verbosity=2)
