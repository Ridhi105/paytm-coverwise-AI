import unittest
from pathlib import Path

from modules.pdf_reader import extract_pages, extract_pages_from_bytes


class PdfReaderTests(unittest.TestCase):
    def setUp(self):
        self.pdf_path = (
            Path(__file__).resolve().parents[1]
            / "documents"
            / "health_policy.pdf"
        )

    def test_extract_pages_from_path(self):
        pages = extract_pages(self.pdf_path)
        self.assertGreater(len(pages), 0)
        self.assertTrue(all(page["text"] for page in pages))

    def test_extract_pages_from_uploaded_bytes(self):
        pages = extract_pages_from_bytes(self.pdf_path.read_bytes())
        self.assertGreater(len(pages), 0)

    def test_empty_upload_is_rejected(self):
        with self.assertRaises(ValueError):
            extract_pages_from_bytes(b"")


if __name__ == "__main__":
    unittest.main()