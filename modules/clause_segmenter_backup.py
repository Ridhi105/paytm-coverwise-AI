
import re


HEADING_PATTERNS = [
    r"^[A-Z]\.\s+.{2,100}$",
    r"^\d+(\.\d+)*[.)]?\s+[A-Za-z].{2,100}$",
    r"^(SECTION|PART|CHAPTER)\s+[A-Z0-9IVX]+.*$",
    r"^(COVERAGE|EXCLUSIONS|DEFINITIONS|CONDITIONS|"
    r"CLAIMS PROCEDURE|WAITING PERIOD|GENERAL CONDITIONS)"
    r"\s*[:\-]?.*$",
]

TARGET_CHARS = 900
MIN_CHARS = 350
MAX_CHARS = 1400


def is_heading(line):
    line = line.strip()

    if not line or len(line) > 120:
        return False

    return any(
        re.match(pattern, line, re.IGNORECASE)
        for pattern in HEADING_PATTERNS
    )


def is_repeated_header(line):
    """Identify common PDF headers and page-number artifacts."""

    if re.fullmatch(r"Page\s+\d+\s+of\s+\d+", line, re.IGNORECASE):
        return True

    if re.fullmatch(r"\d+", line):
        return True

    return False


def segment_pages(pages, max_chars=MAX_CHARS):
    """
    Create heading-aware chunks while preserving source pages.
    Small fragments are merged instead of becoming separate chunks.
    """

    if not pages:
        raise ValueError("No PDF pages provided.")

    if max_chars < 350:
        raise ValueError("max_chars must be at least 350.")

    chunks = []
    current_heading = "General Policy Information"
    current_lines = []
    current_pages = []
    chunk_id = 1

    def save_chunk(force=False):
        nonlocal chunk_id, current_lines, current_pages

        content = "\n".join(current_lines).strip()

        if not content:
            return

        chunks.append({
            "chunk_id": chunk_id,
            "heading": current_heading,
            "page_number": min(current_pages),
            "page_end": max(current_pages),
            "page_numbers": sorted(set(current_pages)),
            "text": content
        })

        chunk_id += 1
        current_lines = []
        current_pages = []

    for page in pages:
        page_number = page["page_number"]

        for raw_line in page["text"].splitlines():
            line = re.sub(r"\s+", " ", raw_line).strip()

            if not line or is_repeated_header(line):
                continue

            if is_heading(line):
                # Avoid creating empty heading-only chunks.
                if current_lines:
                    save_chunk()

                current_heading = line

                # Keep the heading with its clause content.
                current_lines.append(line)
                current_pages.append(page_number)
                continue

            current_lines.append(line)
            current_pages.append(page_number)

            current_size = sum(len(item) for item in current_lines)

            if current_size >= max_chars:
                save_chunk()

    # Save remaining content.
    if current_lines:
        save_chunk()

    return chunks
