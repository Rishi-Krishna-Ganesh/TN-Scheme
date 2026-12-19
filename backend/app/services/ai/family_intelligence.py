"""
Family Welfare Intelligence Engine.
Analyses every household member (Primary Citizen + Spouse, Children, Students,
Unemployed Youth, Senior Citizens, Farmers, Persons with Disabilities) to produce
a consolidated Tamil Nadu Household Welfare Matrix and unified document checklist.
"""
from typing import Any, Dict, List

from app.services.ai.checklist_service import generate_consolidated_checklist
from app.services.ai.ml_recommender import recommender_singleton


def classify_member_life_stage(member_profile: Dict[str, Any]) -> List[str]:
    groups: List[str] = []
    age = int(member_profile.get("age") or 30)
    gender = member_profile.get("gender")
    occ = str(member_profile.get("occupation") or "")
    emp = str(member_profile.get("employment_status") or "")

    if member_profile.get("is_farmer") or "Farmer" in occ:
        groups.append("Farmers")
    if gender == "Female" and age >= 18:
        groups.append("Women")
    if age < 18:
        groups.append("Children")
    if "Student" in occ or "Student" in emp or (5 <= age <= 23 and member_profile.get("is_government_school_student")):
        groups.append("Students")
    if 18 <= age <= 35 and ("Unemployed" in emp or "Unemployed" in occ):
        groups.append("Unemployed Youth")
    if age >= 60:
        groups.append("Senior Citizens")
    if member_profile.get("is_differently_abled"):
        groups.append("Persons with Disabilities")
    if not groups:
        groups.append("General Adult Citizens")
    return groups


def build_member_virtual_profile(
    base_household: Dict[str, Any],
    member: Dict[str, Any],
) -> Dict[str, Any]:
    """Inherits household-level socio-economic context while overriding individual demographics."""
    is_widow = member.get("marital_status") in ("Widowed", "Deserted", "Divorced")
    return {
        **base_household,
        "age": member.get("age"),
        "gender": member.get("gender"),
        "marital_status": member.get("marital_status") or "Single",
        "occupation": member.get("occupation"),
        "employment_status": member.get("employment_status") or (
            "Student" if member.get("occupation") == "Student" else "Unemployed"
        ),
        "education_level": member.get("education_level") or "Secondary (10th)",
        "is_differently_abled": bool(member.get("is_differently_abled", False)),
        "disability_percentage": int(member.get("disability_percentage") or (50 if member.get("is_differently_abled") else 0)),
        "is_farmer": bool(member.get("is_farmer", False)),
        "land_ownership": base_household.get("land_ownership") if member.get("is_farmer") else "Landless",
        "land_area_acres": base_household.get("land_area_acres", 0.0) if member.get("is_farmer") else 0.0,
        "is_pregnant_or_lactating": bool(member.get("is_pregnant_or_lactating", False)),
        "is_government_school_student": bool(member.get("is_government_school_student", False)),
        "is_widow_or_destitute": is_widow,
    }


def analyze_family_welfare(
    primary_name: str,
    primary_profile: Dict[str, Any],
    family_members: List[Dict[str, Any]],
    schemes: List[Dict[str, Any]],
) -> Dict[str, Any]:
    household_entries = [
        {
            "member_name": primary_name,
            "relationship": "Self (Primary Head)",
            "profile": primary_profile,
        }
    ]

    for fm in family_members:
        household_entries.append({
            "member_name": fm.get("member_name", "Family Member"),
            "relationship": fm.get("relationship", "Household Member"),
            "profile": build_member_virtual_profile(primary_profile, fm),
        })

    member_reports: List[Dict[str, Any]] = []
    group_buckets: Dict[str, List[Dict[str, Any]]] = {
        "Farmers": [],
        "Women": [],
        "Children": [],
        "Students": [],
        "Unemployed Youth": [],
        "Senior Citizens": [],
        "Persons with Disabilities": [],
    }

    unique_eligible_schemes: Dict[str, Dict[str, Any]] = {}
    household_benefit_sum = 0.0

    for entry in household_entries:
        m_prof = entry["profile"]
        rec_out = recommender_singleton.recommend(m_prof, schemes, include_ineligible=False)
        top_eligible = [
            r for r in rec_out["recommendations"]
            if r["eligibility_status"] in ("Eligible", "Potentially Eligible")
        ][:8]

        groups = classify_member_life_stage(m_prof)
        member_benefit = sum(
            float(r["scheme"].get("subsidy_amount_inr") or 0.0)
            for r in top_eligible
            if r["eligibility_status"] == "Eligible"
        )

        for r in top_eligible:
            scode = r["scheme"]["scheme_code"]
            if scode not in unique_eligible_schemes:
                unique_eligible_schemes[scode] = r["scheme"]
                if r["eligibility_status"] == "Eligible":
                    household_benefit_sum += float(r["scheme"].get("subsidy_amount_inr") or 0.0)

            for g in groups:
                if g in group_buckets:
                    existing_codes = {x["scheme_code"] for x in group_buckets[g]}
                    if scode not in existing_codes:
                        group_buckets[g].append({
                            "scheme_id": r["scheme"].get("id"),
                            "scheme_code": scode,
                            "name_en": r["scheme"]["name_en"],
                            "name_ta": r["scheme"]["name_ta"],
                            "category": r["scheme"]["category"],
                            "beneficiary_member": entry["member_name"],
                            "eligibility_status": r["eligibility_status"],
                            "match_score": r["match_score"],
                            "benefits_en": r["scheme"]["benefits_en"],
                            "subsidy_amount_inr": r["scheme"].get("subsidy_amount_inr", 0),
                        })

        member_reports.append({
            "member_name": entry["member_name"],
            "relationship": entry["relationship"],
            "age": m_prof.get("age"),
            "gender": m_prof.get("gender"),
            "life_stage_groups": groups,
            "eligible_count": rec_out["summary"]["eligible"],
            "potentially_eligible_count": rec_out["summary"]["potentially_eligible"],
            "estimated_member_benefit_inr": member_benefit,
            "top_recommendations": [
                {
                    "scheme_id": r["scheme"].get("id"),
                    "scheme_code": r["scheme"]["scheme_code"],
                    "name_en": r["scheme"]["name_en"],
                    "name_ta": r["scheme"]["name_ta"],
                    "category": r["scheme"]["category"],
                    "level": r["scheme"]["level"],
                    "eligibility_status": r["eligibility_status"],
                    "match_score": r["match_score"],
                    "why_recommended_en": r["xai"]["why_recommended_en"],
                    "why_recommended_ta": r["xai"]["why_recommended_ta"],
                    "benefits_en": r["scheme"]["benefits_en"],
                    "subsidy_amount_inr": r["scheme"].get("subsidy_amount_inr", 0),
                    "official_url": r["scheme"]["official_url"],
                    "verification_status": r["scheme"]["verification_status"],
                }
                for r in top_eligible
            ],
        })

    consolidated_docs = generate_consolidated_checklist(
        list(unique_eligible_schemes.values()), primary_profile
    )

    return {
        "household_summary": {
            "district": primary_profile.get("district"),
            "residence_type": primary_profile.get("residence_type"),
            "members_analyzed": len(household_entries),
            "unique_qualifying_schemes": len(unique_eligible_schemes),
            "estimated_consolidated_annual_benefit_inr": household_benefit_sum,
        },
        "member_wise_recommendations": member_reports,
        "segment_breakdown": {k: v for k, v in group_buckets.items() if v},
        "household_document_checklist": consolidated_docs["consolidated_documents"],
    }
