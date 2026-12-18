"""Illustrative family protection calculations."""


def _as_non_negative_number(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.0
    return max(0.0, number)


def calculate_family_protection(
    family_members,
    existing_health_cover=0,
    existing_life_cover=0,
    outstanding_obligations=0,
):
    """Calculate illustrative health/life requirements and protection gaps."""

    if not isinstance(family_members, list) or not family_members:
        raise ValueError("At least one family member is required.")

    total_income = 0.0
    health_requirement = 0.0

    for index, member in enumerate(family_members):
        if not isinstance(member, dict):
            raise ValueError("Family members must be dictionaries.")

        age = _as_non_negative_number(member.get("age"))
        income = _as_non_negative_number(member.get("income"))
        total_income += income

        member_health = 500000.0 if index == 0 else 200000.0
        if age > 60:
            member_health *= 1.20
        elif age > 45:
            member_health *= 1.10
        health_requirement += member_health

    obligations = _as_non_negative_number(outstanding_obligations)
    health_cover = _as_non_negative_number(existing_health_cover)
    life_cover = _as_non_negative_number(existing_life_cover)
    life_requirement = total_income * 10 + obligations

    health_gap = max(0.0, health_requirement - health_cover)
    life_gap = max(0.0, life_requirement - life_cover)

    health_ratio = min(1.0, health_cover / health_requirement)
    life_ratio = (
        1.0
        if life_requirement == 0
        else min(1.0, life_cover / life_requirement)
    )
    protection_score = round((health_ratio * 60 + life_ratio * 40), 1)

    risks = []
    if health_gap > 0:
        risks.append("Health cover is below the illustrative family requirement.")
    if life_gap > 0 and total_income > 0:
        risks.append("Life cover may not replace the family's income and obligations.")
    if outstanding_obligations and life_cover < obligations:
        risks.append("Outstanding obligations are not fully covered by life insurance.")

    recommendations = []
    if health_gap > 0:
        recommendations.append(
            "Compare health plans for the remaining health-cover gap."
        )
    if life_gap > 0 and total_income > 0:
        recommendations.append(
            "Review term-life cover against income replacement and debts."
        )
    if not recommendations:
        recommendations.append(
            "Maintain existing cover and review it after major life changes."
        )

    return {
        "family_size": len(family_members),
        "annual_income": total_income,
        "health_requirement": round(health_requirement, 2),
        "existing_health_cover": health_cover,
        "health_gap": round(health_gap, 2),
        "life_requirement": round(life_requirement, 2),
        "existing_life_cover": life_cover,
        "life_gap": round(life_gap, 2),
        "protection_score": protection_score,
        "major_risks": risks,
        "recommendations": recommendations,
        "assumptions": {
            "health_base": "₹5 lakh for the first member",
            "health_additional_member": "₹2 lakh per additional member",
            "life_requirement": "10 times annual income plus obligations",
            "status": "Illustrative only, not actuarial advice",
        },
    }