def calculate_risk(application_data: dict) -> tuple[int, str, list[str]]:
    """
    Educational, explainable rules-based demo score.
    This is NOT a real AML/sanctions/adverse-media screening system.
    """
    score = 10
    reasons = ["Base review score: 10"]
    app_type = application_data.get("application_type")
    country = (application_data.get("country") or "").strip().lower()
    name = (application_data.get("applicant_name") or "").strip()

    if app_type == "business" and not application_data.get("registration_number"):
        score += 25
        reasons.append("Business registration number not provided (+25)")
    if len(name) < 4:
        score += 10
        reasons.append("Applicant name is unusually short (+10)")
    if not country:
        score += 20
        reasons.append("Country information missing (+20)")

    score = min(score, 100)
    level = "low" if score < 30 else "medium" if score < 60 else "high"
    return score, level, reasons
