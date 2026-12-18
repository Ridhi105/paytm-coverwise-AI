"""CSV report generation for CoverWise analysis results."""

import pandas as pd


def generate_csv_report(family_result=None, policy_analysis=None):
    """Generate a readable CSV string from family and policy results."""

    rows = []

    if family_result:
        rows.append({
            "Section": "Family Protection",
            "Item": "Protection score",
            "Value": family_result.get("protection_score"),
            "Page Reference": "",
        })
        for key in [
            "health_requirement",
            "health_gap",
            "life_requirement",
            "life_gap",
        ]:
            rows.append({
                "Section": "Family Protection",
                "Item": key.replace("_", " ").title(),
                "Value": family_result.get(key),
                "Page Reference": "",
            })

    if policy_analysis:
        for category, finding in policy_analysis.items():
            rows.append({
                "Section": "Policy Analysis",
                "Item": category.replace("_", " ").title(),
                "Value": "Detected" if finding.get("detected") else "Not detected",
                "Page Reference": "; ".join(
                    str(page)
                    for evidence in finding.get("evidence", [])
                    for page in evidence.get("page_numbers", [])
                ),
            })

    if not rows:
        rows.append({
            "Section": "CoverWise",
            "Item": "No analysis available",
            "Value": "",
            "Page Reference": "",
        })

    return pd.DataFrame(rows).to_csv(index=False)