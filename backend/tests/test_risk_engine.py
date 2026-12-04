from app.services.risk_engine import calculate_risk

def test_business_without_registration_has_higher_risk():
    score, level, reasons = calculate_risk({
        "application_type": "business",
        "applicant_name": "Acme Ltd",
        "country": "India",
        "registration_number": None,
    })
    assert score == 35
    assert level == "medium"
    assert any("registration number" in reason for reason in reasons)

def test_complete_individual_has_low_base_risk():
    score, level, reasons = calculate_risk({
        "application_type": "individual",
        "applicant_name": "Alex Kumar",
        "country": "India",
    })
    assert score == 10
    assert level == "low"
