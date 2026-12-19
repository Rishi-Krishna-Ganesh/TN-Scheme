"""
Tests for Hybrid AI/ML Recommender Invariance, Explainable AI,
Family Welfare Intelligence, Smart Document Checklist, and Multilingual RAG Chatbot.
"""
import json
from pathlib import Path

from app.services.ai.checklist_service import generate_consolidated_checklist
from app.services.ai.family_intelligence import analyze_family_welfare
from app.services.ai.ml_recommender import recommender_singleton
from app.services.chatbot.rag_chatbot import chatbot_singleton

DATA_DIR = Path(__file__).resolve().parent.parent / "app" / "data"


def _load_all_schemes():
    return json.loads((DATA_DIR / "verified_schemes.json").read_text(encoding="utf-8"))


def test_ml_similarity_never_overrides_mandatory_ineligibility():
    schemes = _load_all_schemes()
    # Profile stuffed with farmer/tribal/disability keywords in interests_notes,
    # BUT actually high-income urban non-farmer non-disabled Male aged 35
    adversarial_profile = {
        "age": 35,
        "gender": "Male",
        "marital_status": "Married",
        "annual_family_income": 1800000,
        "social_category": "General",
        "is_differently_abled": False,
        "disability_percentage": 0,
        "district": "Chennai",
        "residence_type": "Urban",
        "occupation": "Salaried",
        "employment_status": "Salaried",
        "education_level": "Graduate",
        "ration_card_type": "NPHH-NC",
        "is_farmer": False,
        "land_ownership": "Landless",
        "land_area_acres": 0.0,
        "housing_status": "Own Pucca House",
        "interests_notes": "farmer paddy irrigation tribal ST widow pregnant disability scooter rural house kanavu illam",
    }
    out = recommender_singleton.recommend(adversarial_profile, schemes, include_ineligible=True)
    by_code = {r["scheme"]["scheme_code"]: r for r in out["recommendations"]}

    # Despite keyword stuffing, statutory rule engine MUST keep these Ineligible with 0.0 match_score
    for code in ("TN-AGR-001", "TN-WOM-016", "TN-DIS-044", "TN-HOU-047", "TN-SCST-035"):
        assert by_code[code]["eligibility_status"] == "Ineligible"
        assert by_code[code]["match_score"] == 0.0


def test_family_welfare_intelligence_multi_member_household():
    schemes = _load_all_schemes()
    samples = json.loads((DATA_DIR / "sample_profiles.json").read_text(encoding="utf-8"))
    thanjavur_family = samples[0]

    report = analyze_family_welfare(
        primary_name="Murugan S.",
        primary_profile=thanjavur_family["profile"],
        family_members=thanjavur_family["family_members"],
        schemes=schemes,
    )
    assert report["household_summary"]["members_analyzed"] == 5
    assert report["household_summary"]["unique_qualifying_schemes"] >= 10
    segments = report["segment_breakdown"]
    assert "Farmers" in segments
    assert "Women" in segments
    assert "Students" in segments
    assert "Senior Citizens" in segments


def test_smart_document_checklist_deduplication():
    schemes = _load_all_schemes()[:5]
    res = generate_consolidated_checklist(schemes, {"social_category": "General", "marital_status": "Married"})
    assert res["total_unique_documents"] >= 3
    assert res["total_schemes_covered"] == 5


def test_tamil_and_english_and_hindi_grounded_rag_chatbot():
    schemes = _load_all_schemes()

    # 1. Tamil query about farmers
    ta_resp = chatbot_singleton.answer("விவசாயிகளுக்கு என்னென்ன அரசுத் திட்டங்கள் உள்ளன?", schemes)
    assert ta_resp["language"] == "ta"
    assert len(ta_resp["referenced_schemes"]) >= 2
    assert any(s["category"] in ("Agriculture", "Farmers Welfare") for s in ta_resp["referenced_schemes"])

    # 2. English query about housing documents
    en_resp = chatbot_singleton.answer("What documents are required for housing assistance?", schemes)
    assert en_resp["language"] == "en"
    assert en_resp["intent"] == "documents"
    assert any("Patta" in en_resp["answer"] or "Ration Card" in en_resp["answer"] for _ in [1])

    # 3. Hindi query about farmers
    hi_resp = chatbot_singleton.answer("किसानों के लिए कौन सी योजनाएं उपलब्ध हैं?", schemes)
    assert hi_resp["language"] == "hi"
    assert len(hi_resp["referenced_schemes"]) >= 1

    # 4. Out-of-domain query must NOT hallucinate fake schemes
    ood_resp = chatbot_singleton.answer("Mars colonization spaceship subsidy ticket", schemes)
    assert len(ood_resp["referenced_schemes"]) == 0
    assert "never fabricate" in ood_resp["answer"].lower()
