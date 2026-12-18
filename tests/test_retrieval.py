import unittest

from modules.answer_generator import PolicyAnswerGenerator
from modules.hybrid_retriever import HybridRetriever


CHUNKS = [{
    "chunk_id": 1,
    "heading": "Waiting Period",
    "page_number": 10,
    "page_end": 10,
    "page_numbers": [10],
    "text": (
        "Cataract treatment has a waiting period of 12 months. "
        "The exclusion does not apply to claims arising due to an accident."
    ),
}]


class RetrievalTests(unittest.TestCase):
    def test_retrieves_cataract_waiting_period(self):
        retriever = HybridRetriever(top_k=5)
        retriever.index_documents(CHUNKS)
        response = PolicyAnswerGenerator(retriever).generate_answer(
            "What is the cataract waiting period?"
        )

        self.assertEqual(response["status"], "evidence_found")
        self.assertEqual(response["evidence"][0]["page_reference"], "10")
        self.assertIn("12 months", response["simple_explanation"])

    def test_returns_insufficient_evidence_for_unrelated_question(self):
        retriever = HybridRetriever(top_k=5)
        retriever.index_documents(CHUNKS)
        response = PolicyAnswerGenerator(retriever).generate_answer(
            "What is the maternity benefit?"
        )

        self.assertEqual(response["status"], "insufficient_evidence")
        self.assertEqual(response["evidence"], [])


if __name__ == "__main__":
    unittest.main()