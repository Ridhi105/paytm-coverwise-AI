
from pathlib import Path

import pymupdf


def _extract_document(document):
    pages = []

    if document.is_encrypted:
        raise ValueError("The PDF is password protected.")

    if len(document) == 0:
        raise ValueError("The PDF contains no pages.")

    for page_number, page in enumerate(document, start=1):
        text = page.get_text("text").strip()
        styled_lines = []

        page_data = page.get_text("dict")

        for block in page_data["blocks"]:
            if "lines" not in block:
                continue

            for line in block["lines"]:
                spans = line["spans"]
                line_text = "".join(
                    span["text"] for span in spans
                ).strip()

                if not line_text:
                    continue

                styled_lines.append({
                    "text": line_text,
                    "is_bold": any(
                        span["flags"] & 16 for span in spans
                    ),
                    "font_size": max(
                        (span["size"] for span in spans),
                        default=0
                    ),
                })

        pages.append({
            "page_number": page_number,
            "text": text,
            "styled_lines": styled_lines,
        })

    if not any(page["text"] for page in pages):
        raise ValueError("No readable text was found in the PDF.")

    return pages


def extract_pages(pdf_path):
    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    if pdf_path.stat().st_size == 0:
        raise ValueError("The PDF file is empty.")

    try:
        with pymupdf.open(pdf_path) as document:
            return _extract_document(document)
    except pymupdf.FileDataError as error:
        raise ValueError("Unable to read this PDF file.") from error


def extract_pages_from_bytes(pdf_bytes):
    """Extract pages from uploaded PDF bytes."""

    if not pdf_bytes:
        raise ValueError("The uploaded PDF is empty.")

    try:
        with pymupdf.open(stream=pdf_bytes, filetype="pdf") as document:
            return _extract_document(document)
    except pymupdf.FileDataError as error:
        raise ValueError("Unable to read this PDF file.") from error



def extract_full_text(pdf_path):
    """Extract all PDF pages into one text string."""

    pages = extract_pages(pdf_path)

    return "\n\n".join(
        f"[Page {page['page_number']}]\n{page['text']}"
        for page in pages
    )


def get_pdf_info(pdf_path):
    """Return basic PDF information."""

    with pymupdf.open(pdf_path) as document:
        return {
            "total_pages": len(document),
            "metadata": document.metadata
        }
