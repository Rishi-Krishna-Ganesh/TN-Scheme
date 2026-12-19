"""
Explainable AI (XAI) Proof & Justification Generator.
Transforms deterministic rule outputs + ML relevance signals into transparent,
citizen-friendly English and Tamil explanations while surfacing verification warnings.
"""
from typing import Any, Dict, List


def generate_xai_explanation(
    profile: Dict[str, Any],
    scheme: Dict[str, Any],
    rule_eval: Dict[str, Any],
    content_similarity: float,
    ml_relevance_prob: float,
    final_match_score: float,
) -> Dict[str, Any]:
    status = rule_eval["eligibility_status"]
    satisfied = rule_eval["satisfied_conditions"]
    failed = rule_eval["failed_conditions"]
    missing = rule_eval["missing_information"]
    conditionals = rule_eval["conditional_notes"]

    ver_status = scheme.get("verification_status", "Verified")
    verification_warning_en = None
    verification_warning_ta = None

    if ver_status == "Conflicting Information":
        verification_warning_en = (
            f"Verification Alert: Conflicting figures detected across sources. "
            f"{scheme.get('conflict_notes') or 'Please confirm latest terms on the official department portal.'}"
        )
        verification_warning_ta = (
            "சரிபார்ப்பு எச்சரிக்கை: மூல ஆதாரங்களுக்கிடையே தகவல் முரண்பாடு கண்டறியப்பட்டுள்ளது. "
            "அதிகாரப்பூர்வ துறை இணையதளத்தில் உறுதிப்படுத்தவும்."
        )
    elif ver_status == "Outdated":
        verification_warning_en = (
            "Verification Alert: Record verification timestamp is older than standard cycle. "
            "Check with your local Taluk/Block office before applying."
        )
        verification_warning_ta = (
            "சரிபார்ப்பு குறிப்பு: இத்திட்ட விவரம் சமீபத்திய புதுப்பித்தலுக்குக் காத்திருக்கிறது. "
            "வட்டார அலுவலகத்தில் சரிபார்க்கவும்."
        )
    elif ver_status != "Verified":
        verification_warning_en = f"Verification Status: {ver_status}. Never treat unverified details as final confirmation."
        verification_warning_ta = f"சரிபார்ப்பு நிலை: {ver_status}. அதிகாரப்பூர்வ அறிவிப்பைச் சரிபார்க்கவும்."

    district = profile.get("district", "Tamil Nadu")
    sat_count = len(satisfied)

    if status == "Eligible":
        why_en = (
            f"Recommended as Eligible ({final_match_score:.0f}% relevance): You satisfy all {sat_count} mandatory "
            f"statutory conditions for {scheme['name_en']} in {district} district, and your socio-economic profile "
            f"strongly aligns with {scheme['category']} benefits."
        )
        why_ta = (
            f"தகுதியான திட்டமாகப் பரிந்துரைக்கப்படுகிறது ({final_match_score:.0f}% பொருத்தம்): {district} மாவட்டத்திற்கான "
            f"அனைத்து {sat_count} கட்டாய அரசு தகுதி விதிகளையும் நீங்கள் பூர்த்தி செய்துள்ளீர்கள்."
        )
    elif status == "Potentially Eligible":
        cond_summary = "; ".join(c["note_en"] for c in conditionals) or "Subject to seasonal/institutional verification."
        why_en = (
            f"Potentially Eligible ({final_match_score:.0f}% relevance): Core demographic & income rules match ({sat_count} checks passed). "
            f"Final confirmation depends on: {cond_summary}"
        )
        why_ta = (
            f"தகுதி பெற வாய்ப்புள்ளது ({final_match_score:.0f}% பொருத்தம்): அடிப்படைத் தகுதிகள் பொருந்துகின்றன; "
            f"பருவகால / நிறுவனச் சான்று சரிபார்ப்பிற்கு உட்பட்டது."
        )
    elif status == "Requires Additional Information":
        miss_fields = ", ".join(m["field"].replace("_", " ") for m in missing)
        why_en = (
            f"Requires Additional Information: You pass {sat_count} known rules without any disqualification, "
            f"but please update [{miss_fields}] in your profile to confirm eligibility."
        )
        why_ta = (
            f"கூடுதல் விவரம் தேவை: இதுவரை {sat_count} விதிகள் பொருந்துகின்றன. தகுதியை உறுதிப்படுத்த "
            f"[{miss_fields}] விவரங்களை சுயவிவரத்தில் சேர்க்கவும்."
        )
    else:
        fail_reason = failed[0]["detail_en"] if failed else "Mandatory statutory condition not met."
        why_en = f"Not Eligible: Disqualified by mandatory rule — {fail_reason}"
        why_ta = f"தகுதியில்லை: கட்டாய அரசு தகுதி விதி பூர்த்தி செய்யப்படவில்லை ({failed[0]['detail_ta'] if failed else ''})."

    return {
        "eligibility_status": status,
        "match_score": round(final_match_score, 1),
        "score_breakdown": {
            "mandatory_rule_compliance_pct": round(rule_eval["rule_compliance_ratio"] * 100, 1),
            "tfidf_content_similarity_pct": round(content_similarity * 100, 1),
            "ml_priority_probability_pct": round(ml_relevance_prob * 100, 1),
            "note": "ML & content scores rank relevant schemes ONLY after mandatory statutory eligibility rules are evaluated.",
        },
        "why_recommended_en": why_en,
        "why_recommended_ta": why_ta,
        "satisfied_conditions": satisfied,
        "failed_conditions": failed,
        "missing_information": missing,
        "conditional_notes": conditionals,
        "verification_warning_en": verification_warning_en,
        "verification_warning_ta": verification_warning_ta,
    }
