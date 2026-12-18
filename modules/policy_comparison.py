"""Compare policy-health findings without inferring missing terms."""


def compare_policy_health(first_analysis, second_analysis):
    """Compare detected policy topics and supporting page references."""

    categories = sorted(set(first_analysis) | set(second_analysis))
    rows = []

    for category in categories:
        first = first_analysis.get(category, {})
        second = second_analysis.get(category, {})
        first_pages = sorted({
            page
            for item in first.get("evidence", [])
            for page in item.get("page_numbers", [])
        })
        second_pages = sorted({
            page
            for item in second.get("evidence", [])
            for page in item.get("page_numbers", [])
        })

        rows.append({
            "category": category,
            "first_detected": bool(first.get("detected")),
            "second_detected": bool(second.get("detected")),
            "first_pages": first_pages,
            "second_pages": second_pages,
            "comparison": (
                "Both policies contain evidence"
                if first.get("detected") and second.get("detected")
                else "Only the first policy contains evidence"
                if first.get("detected")
                else "Only the second policy contains evidence"
                if second.get("detected")
                else "No evidence detected in either policy"
            ),
        })

    return rows