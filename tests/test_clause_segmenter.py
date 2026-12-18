import unittest
from pathlib import Path

import pymupdf

from modules.clause_segmenter import segment_pages
from modules.pdf_reader import extract_pages, extract_pages_from_bytes


def _create_structurally_different_policy():
    document = pymupdf.open()

    first_page = document.new_page(width=595, height=842)
    first_blocks = [
        ("Aegis Health Plan", 18, "hebo"),
        ("SECTION I: COVERAGE AND BENEFITS", 14, "hebo"),
        ("The plan provides inpatient hospitalisation coverage.", 10, "helv"),
        ("2.1 Waiting Periods", 13, "hebo"),
        ("Specific treatment waiting periods apply for 24 months.", 10, "helv"),
        ("Pre-existing Diseases", 13, "hebo"),
        ("Pre-existing disease cover begins after 36 months.", 10, "helv"),
    ]
    y_position = 60
    for text, size, font_name in first_blocks:
        first_page.insert_text(
            (50, y_position),
            text,
            fontsize=size,
            fontname=font_name,
        )
        y_position += size + 18

    second_page = document.new_page(width=595, height=842)
    second_blocks = [
        ("Exclusions", 13, "hebo"),
        ("Certain procedures are excluded from the policy.", 10, "helv"),
        ("Room Rent Limits", 13, "hebo"),
        ("Normal room rent is capped at 1 percent of sum insured.", 10, "helv"),
        ("Maternity Benefits", 13, "hebo"),
        ("Maternity treatment is covered after a waiting period.", 10, "helv"),
        ("Claim Procedures", 13, "hebo"),
        ("Submit claim documents within thirty days.", 10, "helv"),
        ("Policy Conditions", 13, "hebo"),
        ("The policy terms apply during the insured period.", 10, "helv"),
        ("Portability", 13, "hebo"),
        ("Continuity credit may transfer from a previous insurer.", 10, "helv"),
    ]
    y_position = 60
    for text, size, font_name in second_blocks:
        second_page.insert_text(
            (50, y_position),
            text,
            fontsize=size,
            fontname=font_name,
        )
        y_position += size + 18

    pdf_bytes = document.tobytes()
    document.close()
    return pdf_bytes


class ClauseSegmenterTests(unittest.TestCase):
    def test_bundled_policy_detects_major_sections_without_page_assumptions(self):
        policy_path = (
            Path(__file__).resolve().parents[1]
            / "documents"
            / "health_policy.pdf"
        )
        pages = extract_pages(policy_path)
        chunks = segment_pages(pages)
        headings = [chunk["heading"].lower() for chunk in chunks]

        expected_terms = [
            "waiting",
            "pre-existing",
            "exclusion",
            "room rent",
            "maternity",
            "claim",
            "condition",
            "portability",
            "coverage",
        ]

        for term in expected_terms:
            with self.subTest(term=term):
                self.assertTrue(any(term in heading for heading in headings))

        for chunk in chunks:
            self.assertEqual(
                chunk["page_numbers"],
                sorted(set(chunk["page_numbers"])),
            )
            self.assertEqual(
                chunk["page_number"],
                min(chunk["page_numbers"]),
            )
            self.assertEqual(
                chunk["page_end"],
                max(chunk["page_numbers"]),
            )

    def test_structurally_different_policy_uses_dynamic_heading_detection(self):
        pages = extract_pages_from_bytes(
            _create_structurally_different_policy()
        )
        chunks = segment_pages(pages)
        chunks_by_heading = {
            chunk["heading"]: chunk
            for chunk in chunks
        }

        expected_headings = [
            "SECTION I: COVERAGE AND BENEFITS",
            "2.1 Waiting Periods",
            "Pre-existing Diseases",
            "Exclusions",
            "Room Rent Limits",
            "Maternity Benefits",
            "Claim Procedures",
            "Policy Conditions",
            "Portability",
        ]

        for heading in expected_headings:
            with self.subTest(heading=heading):
                self.assertIn(heading, chunks_by_heading)

        self.assertEqual(
            chunks_by_heading["Room Rent Limits"]["page_numbers"],
            [2],
        )
        self.assertIn(
            "Normal room rent is capped",
            chunks_by_heading["Room Rent Limits"]["text"],
        )
        self.assertNotIn(
            "Maternity treatment",
            chunks_by_heading["Room Rent Limits"]["text"],
        )

    def test_missing_headings_falls_back_to_page_aware_chunks(self):
        pages = [{
            "page_number": 7,
            "text": "This is the first clause.\nThis is the second clause.",
            "styled_lines": [],
        }]

        chunks = segment_pages(pages)

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0]["page_numbers"], [7])
        self.assertIn("first clause", chunks[0]["text"])
        self.assertIn("second clause", chunks[0]["text"])


if __name__ == "__main__":
    unittest.main()
