"""
Unit tests for the Mandatory Deterministic Statutory Rule Engine (`rule_engine.py`).
Verifies strict classification across Eligible, Potentially Eligible,
Requires Additional Information, and Ineligible.
"""
import json
from pathlib import Path
from app.services.ai.rule_engine import evaluate_scheme_eligibility

DATA_DIR = Path(__file__).resolve().parent.parent / "app" / "data"


def _load_scheme(code: str) -> dict:
    schemes = json.loads((DATA_DIR / "verified_schemes.json").read_text(encoding="utf-8"))
    return next(s for s in schemes if s["scheme_code"] == code)


def test_eligible_rural_woman_magalir_urimai():
    scheme = _load_scheme("TN-WOM-016")
    profile = {
        "age": 34,
        "gender": "Female",
        "annual_family_income": 110000,
        "ration_card_type": "PHH",
        "land_area_acres": 1.0,
        "district": "Madurai",
        "residence_type": "Rural",
    }
    res = evaluate_scheme_eligibility(profile, scheme)
    assert res["eligibility_status"] == "Eligible"
    assert len(res["failed_conditions"]) == 0
    assert len(res["satisfied_conditions"]) >= 4


def test_ineligible_when_mandatory_income_or_gender_fails():
    scheme = _load_scheme("TN-WOM-016")
    high_income_male = {
        "age": 34,
        "gender": "Male",
        "annual_family_income": 650000,
        "ration_card_type": "PHH",
        "land_area_acres": 0.0,
        "district": "Chennai",
        "residence_type": "Urban",
    }
    res = evaluate_scheme_eligibility(high_income_male, scheme)
    assert res["eligibility_status"] == "Ineligible"
    failed_fields = {f["field"] for f in res["failed_conditions"]}
    assert "gender" in failed_fields
    assert "annual_family_income" in failed_fields


def test_requires_additional_information_for_voluntary_social_category():
    tahdco_scheme = _load_scheme("TN-SCST-031")
    profile_without_category = {
        "age": 27,
        "gender": "Male",
        "annual_family_income": 140000,
        "social_category": "Prefer Not to Say",
        "district": "Salem",
        "residence_type": "Rural",
    }
    res = evaluate_scheme_eligibility(profile_without_category, tahdco_scheme)
    assert res["eligibility_status"] == "Requires Additional Information"
    missing_fields = {m["field"] for m in res["missing_information"]}
    assert "social_category" in missing_fields


def test_district_specific_cauvery_delta_package():
    delta_scheme = _load_scheme("TN-AGR-004")
    thanjavur_farmer = {
        "age": 45,
        "is_farmer": True,
        "district": "Thanjavur",
        "land_ownership": "Small/Marginal Farmer",
        "land_area_acres": 2.0,
        "crop_type": "Paddy",
    }
    nilgiris_farmer = {
        **thanjavur_farmer,
        "district": "Nilgiris",
    }
    res_delta = evaluate_scheme_eligibility(thanjavur_farmer, delta_scheme)
    res_non_delta = evaluate_scheme_eligibility(nilgiris_farmer, delta_scheme)

    # Seasonal paddy scheme in notified delta district -> Potentially Eligible (seasonal window)
    assert res_delta["eligibility_status"] in ("Eligible", "Potentially Eligible")
    # Non-delta district must be strictly Ineligible
    assert res_non_delta["eligibility_status"] == "Ineligible"


def test_closed_or_archived_scheme_never_eligible():
    scheme = {
        **_load_scheme("TN-HOU-047"),
        "application_status": "Application Closed",
    }
    profile = {
        "age": 40,
        "residence_type": "Rural",
        "annual_family_income": 80000,
        "housing_status": "Kutcha/Hut",
        "district": "Tiruvarur",
    }
    res = evaluate_scheme_eligibility(profile, scheme)
    assert res["eligibility_status"] == "Ineligible"
