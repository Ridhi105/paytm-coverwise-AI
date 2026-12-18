import unittest

from modules.citation_validator import validate_citations


class CitationValidatorTests(unittest.TestCase):
    def test_accepts_exact_source_text_on_a_source_page(self):
        chunks = [{
            "page_numbers": [4],
            "text": "The policy specifies a waiting period.",
        }]
        evidence = [{
            "page_numbers": [4],
            "text": "The policy specifies a waiting period.",
        }]

        result = validate_citations(evidence, chunks)
        self.assertEqual(result["valid"], evidence)
        self.assertEqual(result["invalid"], [])

    def test_rejects_wrong_page(self):
        chunks = [{
            "page_numbers": [4],
            "text": "The policy specifies a waiting period.",
        }]
        evidence = [{
            "page_numbers": [8],
            "text": "The policy specifies a waiting period.",
        }]

        result = validate_citations(evidence, chunks)
        self.assertEqual(result["valid"], [])
        self.assertEqual(result["invalid"], evidence)


if __name__ == "__main__":
    unittest.main()