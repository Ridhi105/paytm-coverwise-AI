"""Validate that answer citations point to source policy chunks."""


def validate_citations(evidence, source_chunks):
    """Return valid citations and invalid citation references."""

    source_by_page = {}
    for chunk in source_chunks:
        for page in chunk.get("page_numbers", []):
            source_by_page.setdefault(page, []).append(chunk)

    valid = []
    invalid = []

    for item in evidence:
        pages = item.get("page_numbers") or [item.get("page_number")]
        page_matches = [
            page for page in pages
            if page in source_by_page
        ]
        text = item.get("text", "").strip()
        source_texts = [
            chunk.get("text", "")
            for page in page_matches
            for chunk in source_by_page[page]
        ]

        text_matches = bool(text) and any(
            text in source_text or source_text in text
            for source_text in source_texts
        )

        if page_matches and text_matches:
            valid.append(item)
        else:
            invalid.append(item)

    return {"valid": valid, "invalid": invalid}