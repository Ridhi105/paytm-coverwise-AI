"""Format-aware, page-preserving policy clause segmentation."""

import re
import statistics


MAX_CHARS = 1600

SECTION_KEYWORDS = {
    "coverage": (
        r"\b(coverage|benefits?|covered benefits?|scope of cover|"
        r"benefits covered)\b"
    ),
    "waiting_period": r"\bwaiting periods?\b",
    "pre_existing": (
        r"\bpre[\s-]*existing (?:disease|diseases|condition|conditions)\b"
    ),
    "exclusion": r"\b(exclusions?|not covered|excluded)\b",
    "room_rent": r"\b(room[\s-]*rent|icu (?:room )?rent|room limits?)\b",
    "maternity": r"\b(maternity|childbirth|caesarean|cesarean)\b",
    "claim": (
        r"\b(claim (?:procedures?|process(?:es)?|requirements?|intimation|"
        r"notification)|claims procedure|claim settlement)\b"
    ),
    "conditions": (
        r"\b(policy conditions?|general conditions?|terms and conditions?|"
        r"policy terms)\b"
    ),
    "portability": r"\bportability\b",
}

STRUCTURAL_HEADING_PATTERNS = (
    r"^(?:section|part|chapter|schedule|clause|article)\s+"
    r"[A-Za-z0-9]+(?:[.:)\-]\s*|\s+).{2,}",
    r"^(?:\(?[A-Z0-9]+(?:\.[A-Z0-9]+)*\)?)[.)-]\s+.{2,}",
    r"^(?:\(?[IVXLCDM]+\)?)[.)-]\s+.{2,}",
    r"^[A-Z]\s*[.)]\s+.{2,}",
    r"^\d+(?:\.\d+)+(?:[.)]|\s+-?\s*)\s*.{2,}",
)

SENTENCE_MARKERS = (
    " is a ",
    " is an ",
    " means ",
    " refers to ",
    " shall be ",
    " will be ",
    " provides ",
    " under the ",
    " any expense ",
    " this policy ",
    " the policy ",
    " we will ",
    " you must ",
)


def clean_line(text):
    return re.sub(r"\s+", " ", str(text)).strip()


def is_repeated_header(text):
    if not text:
        return True

    return bool(
        re.fullmatch(r"Page\s+\d+\s+(?:of\s+\d+)?", text, re.IGNORECASE)
        or re.fullmatch(r"\d+", text)
        or re.fullmatch(r"Page\s+\d+", text, re.IGNORECASE)
    )


def _is_short_heading(text):
    return 3 <= len(text) <= 120


def _has_sentence_shape(text):
    lowered = f" {text.lower()} "

    if any(marker in lowered for marker in SENTENCE_MARKERS):
        return True

    if text.endswith(".") and not text.endswith(("No.", "Inc.", "Ltd.")):
        return True

    if len(text) > 80 and ("," in text or ";" in text):
        return True

    numbered_title = re.match(
        r"^(?:\(?[A-Za-z0-9IVXLCDM]+\)?)[.)]\s+(.+)",
        text,
        re.IGNORECASE,
    )
    candidate = numbered_title.group(1) if numbered_title else text

    if re.match(
        r"^(?:after|before|following|where|when|if|in case|in respect of|"
        r"the|this|these|those|any|all|each|every|under|in|as|such|"
        r"you|we|a|an|mentioned)\b",
        candidate,
        re.IGNORECASE,
    ):
        return True

    sentence_boundary = re.search(r"[.!?]\s+[A-Z]", text)
    if sentence_boundary:
        prefix = text[:sentence_boundary.start()].strip()
        if not re.fullmatch(
            r"(?:\d+|[A-Za-z]|[IVXLCDM]+)",
            prefix,
            re.IGNORECASE,
        ):
            return True

    return bool(
        re.search(r"\b(?:shall|will|must|may|can|does|has|have)\b", lowered)
    )


def _structural_heading(text):
    if not _is_short_heading(text):
        return False

    if (
        _has_sentence_shape(text)
        and not text.endswith(":")
        and not re.match(
            r"^[A-Z][.)]\s+For Policies",
            text,
            re.IGNORECASE,
        )
    ):
        return False

    if re.match(
        r"^\s*(?:[a-z]|[ivxlcdm]+)[.)]\s+([a-z])",
        text,
        re.IGNORECASE,
    ):
        return False

    if re.match(
        r"^\d+(?:\.\d+)+\s+(?:lakhs?|crores?|years?|months?|days?|%)\b",
        text,
        re.IGNORECASE,
    ):
        return False

    return any(
        re.match(pattern, text, re.IGNORECASE)
        for pattern in STRUCTURAL_HEADING_PATTERNS
    )


def _keyword_heading(text):
    if not _is_short_heading(text):
        return False

    if _has_sentence_shape(text) and not text.endswith(":"):
        return False

    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in SECTION_KEYWORDS.values()
    )


def _is_all_caps(text):
    letters = [character for character in text if character.isalpha()]
    return bool(letters) and all(character.isupper() for character in letters)


def _is_title_case(text):
    words = [
        word
        for word in re.findall(r"[A-Za-z]+", text)
        if word.lower()
        not in {"a", "an", "and", "or", "of", "for", "the", "to", "in", "on"}
    ]
    if not words:
        return False

    return sum(word[0].isupper() for word in words) / len(words) >= 0.75


def _page_font_context(lines):
    sizes = [
        item["font_size"]
        for item in lines
        if item.get("font_size", 0) > 0
    ]

    numeric_lines = sum(
        bool(
            re.match(
                r"^\s*(?:\d+(?:[.,]\d+)*|[A-Z]{1,4}\s+\d)",
                item["text"],
            )
        )
        for item in lines
    )
    short_bold_lines = sum(
        bool(
            item.get("bold")
            and len(item["text"]) <= 30
        )
        for item in lines
    )
    table_like = (
        len(lines) >= 8
        and (
            numeric_lines >= 5
            and numeric_lines / len(lines) >= 0.25
            or short_bold_lines >= 5
            and short_bold_lines / len(lines) >= 0.30
        )
    )

    if not sizes:
        return {
            "median": 0.0,
            "maximum": 0.0,
            "table_like": table_like,
        }

    return {
        "median": statistics.median(sizes),
        "maximum": max(sizes),
        "table_like": table_like,
    }


def _heading_score(item, page_context):
    text = item["text"]
    if not text or not _is_short_heading(text) or is_repeated_header(text):
        return 0.0

    structural = _structural_heading(text)
    keyword = _keyword_heading(text)

    if page_context.get("table_like") and not (structural or keyword):
        return 0.0

    score = 0.0

    if structural:
        score += 2.5
    if keyword:
        score += 3.0
    if item.get("bold"):
        score += 1.5
    if _is_all_caps(text):
        score += 1.0
    if _is_title_case(text):
        score += 0.5
    if _is_short_heading(text):
        score += 0.5

    font_size = item.get("font_size", 0.0)
    median_size = page_context.get("median", 0.0)
    if font_size > 0 and median_size > 0:
        if font_size >= median_size + 1.5:
            score += 2.0
        elif font_size >= median_size + 0.5:
            score += 1.0

    if _has_sentence_shape(text) and not (structural or keyword):
        score -= 3.0

    return score


def is_policy_heading(item, page_number=None, page_context=None):
    """Detect a heading using structure, keywords, and font/style evidence."""

    del page_number
    return _heading_score(
        item,
        page_context or {
            "median": 0.0,
            "maximum": 0.0,
            "table_like": False,
        },
    ) >= 2.5


def get_page_lines(page):
    """Extract cleaned lines while preserving bold and font-size evidence."""

    if page.get("styled_lines"):
        lines = [
            {
                "text": clean_line(item.get("text", "")),
                "bold": bool(item.get("is_bold", False)),
                "font_size": float(item.get("font_size", 0.0) or 0.0),
            }
            for item in page["styled_lines"]
        ]
    else:
        lines = [
            {
                "text": clean_line(line),
                "bold": False,
                "font_size": 0.0,
            }
            for line in page.get("text", "").splitlines()
        ]

    merged = []
    index = 0

    while index < len(lines):
        current = lines[index]
        if not current["text"]:
            index += 1
            continue

        if (
            re.fullmatch(
                r"(?:\([A-Z0-9IVXLCDM]+\)|[A-Z0-9]+[.)])",
                current["text"],
                re.IGNORECASE,
            )
            and index + 1 < len(lines)
            and lines[index + 1]["bold"]
        ):
            following = lines[index + 1]
            merged.append({
                "text": clean_line(
                    current["text"] + " " + following["text"]
                ),
                "bold": True,
                "font_size": max(
                    current["font_size"],
                    following["font_size"],
                ),
            })
            index += 2
            continue

        merged.append(current)
        index += 1

    return merged


def split_long_line(text, max_chars):
    """Split oversized text at sentence or word boundaries."""

    if len(text) <= max_chars:
        return [text]

    sentences = re.split(
        r"(?<=[.!?])\s+(?=[A-Z0-9])",
        text,
    )
    parts = []

    for sentence in sentences:
        if len(sentence) <= max_chars:
            parts.append(sentence)
            continue

        words = sentence.split()
        current = ""

        for word in words:
            candidate = f"{current} {word}".strip()
            if current and len(candidate) > max_chars:
                parts.append(current)
                current = word
            else:
                current = candidate

        if current:
            parts.append(current)

    return parts


def segment_pages(pages, max_chars=MAX_CHARS):
    """Create heading-aware chunks with original source page numbers."""

    if not pages:
        raise ValueError("No PDF pages provided.")

    if max_chars < 350:
        raise ValueError("max_chars must be at least 350.")

    chunks = []
    current_heading = "General Policy Information"
    current_lines = []
    current_pages = []
    chunk_id = 1

    def current_size():
        return sum(len(line) + 1 for line in current_lines)

    def save_chunk():
        nonlocal chunk_id, current_lines, current_pages

        content = "\n".join(current_lines).strip()
        if not content:
            return

        page_numbers = sorted(set(current_pages))
        chunks.append({
            "chunk_id": chunk_id,
            "heading": current_heading,
            "page_number": min(page_numbers),
            "page_end": max(page_numbers),
            "page_numbers": page_numbers,
            "text": content,
        })

        chunk_id += 1
        current_lines = []
        current_pages = []

    def add_line(text, page_number):
        for part in split_long_line(text, max_chars):
            if current_lines and current_size() + len(part) + 1 > max_chars:
                save_chunk()

            current_lines.append(part)
            current_pages.append(page_number)

            if current_size() >= max_chars:
                save_chunk()

    previous_page_number = None

    for page_index, page in enumerate(pages, start=1):
        page_number = page.get("page_number", page_index)
        lines = get_page_lines(page)
        page_context = _page_font_context(lines)

        if (
            previous_page_number is not None
            and current_lines
            and current_heading == "General Policy Information"
        ):
            save_chunk()

        previous_page_number = page_number

        for item in lines:
            text = item["text"]
            if not text or is_repeated_header(text):
                continue

            if is_policy_heading(
                item,
                page_number=page_number,
                page_context=page_context,
            ):
                if current_lines:
                    save_chunk()

                current_heading = text
                add_line(text, page_number)
            else:
                add_line(text, page_number)

    if current_lines:
        save_chunk()

    return chunks
