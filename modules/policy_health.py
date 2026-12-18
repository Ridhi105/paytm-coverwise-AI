"""Policy-health analysis based only on extracted document evidence."""

import re


DETECTION_RULES = {
    "waiting_periods": [
        r"\bwaiting period\b",
        r"\bwaiting periods\b",
    ],
    "exclusions": [
        r"\bexcluded\b",
        r"\bexclusion\b",
        r"\bnot covered\b",
    ],
    "room_rent": [
        r"\broom rent\b",
        r"\broom-rent\b",
        r"\bicu\b",
    ],
    "maternity": [
        r"\bmaternity\b",
        r"\bchildbirth\b",
        r"\bcaesarean\b",
    ],
    "pre_existing_disease": [
        r"\bpre-existing disease\b",
        r"\bpre existing disease\b",
        r"\bpre-existing conditions?\b",
    ],
}


def _excerpt(text, pattern, width=420):
    match = re.search(pattern, text, re.IGNORECASE)
    if not match:
        return ""

    start = max(0, match.start() - 140)
    end = min(len(text), match.end() + width)
    excerpt = re.sub(r"\s+", " ", text[start:end]).strip()
    if start > 0:
        excerpt = "..." + excerpt
    if end < len(text):
        excerpt += "..."
    return excerpt


def analyze_policy_health(chunks):
    """Detect policy topics and retain the exact supporting text."""

    if not isinstance(chunks, list) or not chunks:
        raise ValueError("Policy chunks are required.")

    findings = {
        key: {"detected": False, "evidence": []}
        for key in DETECTION_RULES
    }

    for chunk in chunks:
        text = str(chunk.get("text", "")).strip()
        heading = str(chunk.get("heading", "")).strip()
        combined = f"{heading}\n{text}"

        for category, patterns in DETECTION_RULES.items():
            matched_pattern = next(
                (
                    pattern
                    for pattern in patterns
                    if re.search(pattern, combined, re.IGNORECASE)
                ),
                None,
            )
            if not matched_pattern:
                continue

            excerpt = _excerpt(combined, matched_pattern)
            findings[category]["detected"] = True
            findings[category]["evidence"].append({
                "heading": heading or "Policy clause",
                "page_number": chunk.get("page_number"),
                "page_end": chunk.get("page_end"),
                "page_numbers": chunk.get("page_numbers", []),
                "text": excerpt,
            })

    return findings