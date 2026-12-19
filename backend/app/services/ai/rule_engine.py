"""
Deterministic Statutory Rule-Based Eligibility Engine.

CRITICAL INVARIANT:
Machine learning similarity or probability scores MUST NEVER override mandatory statutory
government eligibility rules. Every scheme is deterministically evaluated into one of:
  - "Eligible"
  - "Potentially Eligible"
  - "Requires Additional Information"
  - "Ineligible"
"""
from typing import Any, Dict, List, Tuple

EDUCATION_RANK: Dict[str, int] = {
    "no formal education": 0,
    "pre-school": 0,
    "primary school": 1,
    "middle school (8th)": 2,
    "secondary (10th)": 3,
    "higher secondary (12th)": 4,
    "diploma / iti": 5,
    "graduate": 6,
    "postgraduate": 7,
    "doctorate / phd": 8,
}


def _edu_level_to_rank(level: Any) -> int:
    if not level:
        return -1
    norm = str(level).strip().lower()
    if norm in EDUCATION_RANK:
        return EDUCATION_RANK[norm]
    if "phd" in norm or "doctor" in norm:
        return 8
    if "post" in norm or "pg" in norm or "master" in norm:
        return 7
    if "grad" in norm or "degree" in norm or "b.e" in norm or "b.sc" in norm or "b.a" in norm:
        return 6
    if "diploma" in norm or "iti" in norm or "polytechnic" in norm:
        return 5
    if "12" in norm or "hsc" in norm or "higher secondary" in norm:
        return 4
    if "10" in norm or "sslc" in norm or "secondary" in norm:
        return 3
    if "8" in norm or "middle" in norm:
        return 2
    if "primary" in norm or "5" in norm or "school" in norm:
        return 1
    return 0


def evaluate_scheme_eligibility(
    profile: Dict[str, Any],
    scheme: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Evaluates a citizen profile dictionary against a scheme's structured `eligibility_rules`.
    Returns strict status + detailed satisfied, failed, missing, and conditional checks.
    """
    rules: Dict[str, Any] = scheme.get("eligibility_rules") or {}
    satisfied: List[Dict[str, str]] = []
    failed: List[Dict[str, str]] = []
    missing: List[Dict[str, str]] = []
    conditional_notes: List[Dict[str, str]] = []

    app_status = scheme.get("application_status", "Open")
    ver_status = scheme.get("verification_status", "Verified")

    if app_status == "Application Closed" or ver_status in ("Application Closed", "Archived"):
        failed.append({
            "field": "application_status",
            "rule_en": "Scheme application window must be currently active",
            "rule_ta": "திட்ட விண்ணப்பக் காலம் செயல்பாட்டில் இருக்க வேண்டும்",
            "detail_en": f"Current scheme status is '{app_status}' ({ver_status}).",
            "detail_ta": f"தற்போதைய விண்ணப்ப நிலை: {app_status}.",
        })

    # 1. Age restrictions
    min_age = rules.get("min_age")
    max_age = rules.get("max_age")
    age = profile.get("age")
    if min_age is not None or max_age is not None:
        if age is None:
            missing.append({
                "field": "age",
                "prompt_en": f"Provide your age (Required: {min_age or 0} to {max_age or 'above'} years).",
                "prompt_ta": f"உங்கள் வயதை உள்ளிடவும் (தேவை: {min_age or 0} - {max_age or 'மேல்'} வயது).",
            })
        else:
            below_min = min_age is not None and age < min_age
            above_max = max_age is not None and age > max_age
            range_txt = f"{min_age}+" if max_age is None else (f"<={max_age}" if min_age is None else f"{min_age}–{max_age}")
            if below_min or above_max:
                failed.append({
                    "field": "age",
                    "rule_en": f"Age must be within {range_txt} years",
                    "rule_ta": f"வயது வரம்பு {range_txt} ஆண்டுகளுக்குள் இருக்க வேண்டும்",
                    "detail_en": f"Citizen age is {age} years (required: {range_txt}).",
                    "detail_ta": f"உங்கள் வயது {age} (தேவை: {range_txt}).",
                })
            else:
                satisfied.append({
                    "field": "age",
                    "detail_en": f"Age {age} meets statutory limit ({range_txt} years).",
                    "detail_ta": f"வயது {age} தகுதி வரம்பிற்குள் ({range_txt}) உள்ளது.",
                })

    # 2. Gender restrictions
    allowed_genders = rules.get("allowed_genders")
    if allowed_genders:
        gender = profile.get("gender")
        if not gender:
            missing.append({
                "field": "gender",
                "prompt_en": f"Specify gender (Eligible: {', '.join(allowed_genders)}).",
                "prompt_ta": "பாலின விவரத்தைக் குறிப்பிடவும்.",
            })
        elif gender not in allowed_genders:
            failed.append({
                "field": "gender",
                "rule_en": f"Restricted to {', '.join(allowed_genders)} beneficiaries",
                "rule_ta": f"{', '.join(allowed_genders)} பயனாளிகளுக்கு மட்டும்",
                "detail_en": f"Profile gender '{gender}' does not match {', '.join(allowed_genders)}.",
                "detail_ta": f"பாலினம் ({gender}) திட்ட விதிக்குப் பொருந்தவில்லை.",
            })
        else:
            satisfied.append({
                "field": "gender",
                "detail_en": f"Gender '{gender}' qualifies.",
                "detail_ta": f"பாலினத் தகுதி ({gender}) பூர்த்தி செய்யப்பட்டுள்ளது.",
            })

    # 3. Marital status conditions
    allowed_marital = rules.get("allowed_marital_statuses")
    if allowed_marital:
        marital = profile.get("marital_status")
        is_widow_flag = bool(profile.get("is_widow_or_destitute"))
        if not marital and not is_widow_flag:
            missing.append({
                "field": "marital_status",
                "prompt_en": f"Provide marital status (Eligible: {', '.join(allowed_marital)}).",
                "prompt_ta": "திருமண நிலையைக் குறிப்பிடவும்.",
            })
        elif (marital in allowed_marital) or (is_widow_flag and "Widowed" in allowed_marital):
            satisfied.append({
                "field": "marital_status",
                "detail_en": f"Marital status '{marital or 'Widowed/Destitute'}' qualifies.",
                "detail_ta": "திருமண நிலைத் தகுதி பூர்த்தி செய்யப்பட்டுள்ளது.",
            })
        else:
            failed.append({
                "field": "marital_status",
                "rule_en": f"Applicable to {', '.join(allowed_marital)} applicants",
                "rule_ta": "குறிப்பிட்ட திருமண நிலை பயனாளிகளுக்கு மட்டும்",
                "detail_en": f"Marital status '{marital}' is outside {', '.join(allowed_marital)}.",
                "detail_ta": f"திருமண நிலை ({marital}) பொருந்தவில்லை.",
            })

    # 4. Annual family income ceiling
    max_income = rules.get("max_annual_income")
    if max_income is not None:
        # Special statutory exception: TN Differently-abled unemployed youth allowance has no income limit
        exempt_disability_income = (
            scheme.get("scheme_code") == "TN-EMP-051" and bool(profile.get("is_differently_abled"))
        )
        income = profile.get("annual_family_income")
        if exempt_disability_income:
            satisfied.append({
                "field": "annual_family_income",
                "detail_en": "Income ceiling exempted for differently-abled applicant under Tamil Nadu rules.",
                "detail_ta": "மாற்றுத்திறனாளிகளுக்கு வருமான வரம்பிலிருந்து விலக்கு அளிக்கப்பட்டுள்ளது.",
            })
        elif income is None:
            missing.append({
                "field": "annual_family_income",
                "prompt_en": f"Provide annual family income (Must be <= Rs. {max_income:,.0f}).",
                "prompt_ta": f"ஆண்டு குடும்ப வருமானத்தைக் குறிப்பிடவும் (வரம்பு: ரூ. {max_income:,.0f}).",
            })
        elif float(income) > float(max_income):
            failed.append({
                "field": "annual_family_income",
                "rule_en": f"Annual family income must not exceed Rs. {max_income:,.0f}",
                "rule_ta": f"ஆண்டு குடும்ப வருமானம் ரூ. {max_income:,.0f}-க்குள் இருக்க வேண்டும்",
                "detail_en": f"Reported income Rs. {float(income):,.0f} exceeds ceiling of Rs. {max_income:,.0f}.",
                "detail_ta": f"உங்கள் ஆண்டு வருமானம் (ரூ. {float(income):,.0f}) அரசு வரம்பை விட அதிகம்.",
            })
        else:
            satisfied.append({
                "field": "annual_family_income",
                "detail_en": f"Annual family income Rs. {float(income):,.0f} is within Rs. {max_income:,.0f} limit.",
                "detail_ta": f"குடும்ப ஆண்டு வருமானம் ரூ. {float(income):,.0f} வரம்பிற்குள் (ரூ. {max_income:,.0f}) உள்ளது.",
            })

    # 5. Voluntary Social / Community Category restrictions
    allowed_cats = rules.get("allowed_categories")
    if allowed_cats:
        cat = profile.get("social_category")
        if not cat or cat == "Prefer Not to Say":
            missing.append({
                "field": "social_category",
                "prompt_en": f"Voluntary social category required to confirm this community-specific scheme ({', '.join(allowed_cats)}).",
                "prompt_ta": f"இத்திட்டத் தகுதியை உறுதிப்படுத்த சமூகப் பிரிவு விவரம் தேவை ({', '.join(allowed_cats)}).",
            })
        elif cat not in allowed_cats:
            failed.append({
                "field": "social_category",
                "rule_en": f"Targeted specifically at {', '.join(allowed_cats)} communities",
                "rule_ta": f"{', '.join(allowed_cats)} சமூகப் பிரிவினருக்கான சிறப்புத் திட்டம்",
                "detail_en": f"Category '{cat}' is not among {', '.join(allowed_cats)}.",
                "detail_ta": f"சமூகப் பிரிவு ({cat}) இத்திட்டத்திற்குப் பொருந்தாது.",
            })
        else:
            satisfied.append({
                "field": "social_category",
                "detail_en": f"Social category '{cat}' matches target community ({', '.join(allowed_cats)}).",
                "detail_ta": f"சமூகப் பிரிவு ({cat}) தகுதி பெறுகிறது.",
            })

    # 6. Disability conditions
    if rules.get("requires_disability"):
        is_disabled = profile.get("is_differently_abled")
        pct = int(profile.get("disability_percentage") or 0)
        min_pct = int(rules.get("min_disability_pct") or 40)
        if not is_disabled:
            failed.append({
                "field": "is_differently_abled",
                "rule_en": f"Exclusively for Persons with Benchmark Disability (>={min_pct}%)",
                "rule_ta": f"மாற்றுத்திறனாளிகளுக்கான ({min_pct}%+) சிறப்புத் திட்டம்",
                "detail_en": "Profile does not indicate benchmark disability.",
                "detail_ta": "மாற்றுத்திறனாளி பிரிவு குறிப்பிடப்படவில்லை.",
            })
        elif pct > 0 and pct < min_pct:
            failed.append({
                "field": "disability_percentage",
                "rule_en": f"Minimum disability percentage required is {min_pct}%",
                "rule_ta": f"குறைந்தபட்ச மாற்றுத்திறன் சதவீதம் {min_pct}% தேவை",
                "detail_en": f"Disability percentage ({pct}%) is below {min_pct}%.",
                "detail_ta": f"மாற்றுத்திறன் சதவீதம் ({pct}%) குறைந்தபட்ச வரம்பை விடக் குறைவு.",
            })
        elif pct == 0:
            missing.append({
                "field": "disability_percentage",
                "prompt_en": f"Confirm UDID benchmark disability percentage (>={min_pct}%).",
                "prompt_ta": f"மாற்றுத்திறன் சதவீதத்தை ({min_pct}%+) உறுதிப்படுத்தவும்.",
            })
        else:
            satisfied.append({
                "field": "is_differently_abled",
                "detail_en": f"Benchmark disability ({pct}%) meets >= {min_pct}% requirement.",
                "detail_ta": f"மாற்றுத்திறன் தகுதி ({pct}%) பூர்த்தி செய்யப்பட்டுள்ளது.",
            })

    # 7. Rural / Urban residence check
    allowed_res = rules.get("allowed_residence")
    if allowed_res:
        res = profile.get("residence_type")
        if not res:
            missing.append({
                "field": "residence_type",
                "prompt_en": f"Select Rural or Urban residence (Eligible: {', '.join(allowed_res)}).",
                "prompt_ta": "ஊரக / நகர்ப்புற குடியிருப்பு வகையைத் தேர்ந்தெடுக்கவும்.",
            })
        elif res not in allowed_res:
            failed.append({
                "field": "residence_type",
                "rule_en": f"Applicable to {', '.join(allowed_res)} residents only",
                "rule_ta": f"{'ஊரகப்' if 'Rural' in allowed_res else 'நகர்ப்புறப்'} பகுதி மக்களுக்கு மட்டும்",
                "detail_en": f"Residence is '{res}', whereas scheme targets {', '.join(allowed_res)} areas.",
                "detail_ta": f"உங்கள் குடியிருப்புப் பகுதி ({res}) இத்திட்டத்திற்குப் பொருந்தாது.",
            })
        else:
            satisfied.append({
                "field": "residence_type",
                "detail_en": f"{res} residence matches scheme geography.",
                "detail_ta": f"குடியிருப்புப் பகுதி ({res}) பொருந்துகிறது.",
            })

    # 8. District-level location restriction (all 38 districts supported)
    allowed_districts = rules.get("allowed_districts")
    district = profile.get("district")
    if allowed_districts:
        if not district:
            missing.append({
                "field": "district",
                "prompt_en": "Select your Tamil Nadu district.",
                "prompt_ta": "உங்கள் மாவட்டத்தைத் தேர்ந்தெடுக்கவும்.",
            })
        elif district not in allowed_districts:
            failed.append({
                "field": "district",
                "rule_en": f"Regional scheme limited to notified districts ({', '.join(allowed_districts[:5])}{'...' if len(allowed_districts) > 5 else ''})",
                "rule_ta": "குறிப்பிட்ட மாவட்டங்களுக்கு மட்டும் பொருந்தும் மண்டலத் திட்டம்",
                "detail_en": f"District '{district}' is not in the notified district list for this regional package.",
                "detail_ta": f"உங்கள் மாவட்டம் ({district}) இச்சிறப்பு மண்டலத் திட்டப் பட்டியலில் இல்லை.",
            })
        else:
            satisfied.append({
                "field": "district",
                "detail_en": f"District '{district}' is an eligible notified district.",
                "detail_ta": f"உங்கள் மாவட்டம் ({district}) இத்திட்டத்திற்குத் தகுதி பெற்றுள்ளது.",
            })
    elif district:
        satisfied.append({
            "field": "district",
            "detail_en": f"Active across all 38 Tamil Nadu districts including {district}.",
            "detail_ta": f"{district} உட்பட தமிழ்நாட்டின் அனைத்து 38 மாவட்டங்களிலும் செயல்பாட்டில் உள்ளது.",
        })

    # 9. Agricultural & Land ownership rules
    if rules.get("requires_farmer"):
        is_farmer = bool(profile.get("is_farmer")) or (
            str(profile.get("occupation") or "").lower() in ("farmer / cultivator", "farmer", "agricultural labourer")
        )
        if not is_farmer:
            failed.append({
                "field": "is_farmer",
                "rule_en": "Applicant must be engaged in farming / agricultural activity",
                "rule_ta": "விவசாயம் / வேளாண் சார்ந்த தொழிலில் ஈடுபடுபவராக இருக்க வேண்டும்",
                "detail_en": "Profile indicates non-agricultural background.",
                "detail_ta": "வேளாண் பின்னணி குறிப்பிடப்படவில்லை.",
            })
        else:
            satisfied.append({
                "field": "is_farmer",
                "detail_en": "Agricultural / farming background confirmed.",
                "detail_ta": "விவசாயப் பின்னணி உறுதி செய்யப்பட்டது.",
            })

    allowed_land = rules.get("allowed_land_ownership")
    if allowed_land:
        land_own = profile.get("land_ownership")
        if not land_own:
            missing.append({
                "field": "land_ownership",
                "prompt_en": f"Specify land ownership category ({', '.join(allowed_land)}).",
                "prompt_ta": "நில உடைமை வகையைக் குறிப்பிடவும்.",
            })
        elif land_own not in allowed_land:
            failed.append({
                "field": "land_ownership",
                "rule_en": f"Land ownership must be one of: {', '.join(allowed_land)}",
                "rule_ta": "குறிப்பிட்ட நில உடைமைப் பிரிவினருக்கு மட்டும்",
                "detail_en": f"Land status '{land_own}' does not match {', '.join(allowed_land)}.",
                "detail_ta": f"நில உடைமை நிலை ({land_own}) பொருந்தவில்லை.",
            })
        else:
            satisfied.append({
                "field": "land_ownership",
                "detail_en": f"Land ownership '{land_own}' qualifies.",
                "detail_ta": f"நில உடைமை வகை ({land_own}) தகுதி பெறுகிறது.",
            })

    min_acres = rules.get("min_land_acres")
    max_acres = rules.get("max_land_acres")
    acres = profile.get("land_area_acres")
    if min_acres is not None:
        if acres is None:
            missing.append({
                "field": "land_area_acres",
                "prompt_en": f"Enter cultivable land area in acres (Minimum {min_acres} acres).",
                "prompt_ta": f"சாகுபடி நிலப்பரப்பை ஏக்கரில் குறிப்பிடவும் (குறைந்தது {min_acres} ஏக்கர்).",
            })
        elif float(acres) < float(min_acres):
            failed.append({
                "field": "land_area_acres",
                "rule_en": f"Requires at least {min_acres} acres of agricultural land",
                "rule_ta": f"குறைந்தபட்சம் {min_acres} ஏக்கர் விவசாய நிலம் தேவை",
                "detail_en": f"Land area {acres} acres is below minimum {min_acres} acres.",
                "detail_ta": f"நிலப்பரப்பு ({acres} ஏக்கர்) குறைந்தபட்ச அளவை விடக் குறைவு.",
            })
        else:
            satisfied.append({
                "field": "land_area_acres",
                "detail_en": f"Landholding ({acres} acres) satisfies >= {min_acres} acres rule.",
                "detail_ta": f"நிலப்பரப்பு ({acres} ஏக்கர்) தகுதி வரம்பைப் பூர்த்தி செய்கிறது.",
            })

    if max_acres is not None and acres is not None:
        if float(acres) > float(max_acres):
            failed.append({
                "field": "land_area_acres",
                "rule_en": f"Landholding must not exceed {max_acres} acres",
                "rule_ta": f"நில உடைமை உச்சவரம்பு {max_acres} ஏக்கருக்குள் இருக்க வேண்டும்",
                "detail_en": f"Land area {acres} acres exceeds ceiling of {max_acres} acres.",
                "detail_ta": f"நிலப்பரப்பு ({acres} ஏக்கர்) உச்சவரம்பை விட அதிகம்.",
            })

    # Crop check (soft/seasonal check if farmer hasn't typed exact crop yet)
    allowed_crops = rules.get("allowed_crops")
    if allowed_crops:
        crop = (profile.get("crop_type") or "").strip()
        if not crop:
            conditional_notes.append({
                "field": "crop_type",
                "note_en": f"Applicable when cultivating {', '.join(allowed_crops)} during notified season.",
                "note_ta": f"{', '.join(allowed_crops)} சாகுபடி செய்யும் பருவத்திற்குப் பொருந்தும்.",
            })
        elif any(c.lower() in crop.lower() for c in allowed_crops):
            satisfied.append({
                "field": "crop_type",
                "detail_en": f"Cultivated crop '{crop}' matches notified crop package.",
                "detail_ta": f"பயிர் வகை ({crop}) சிறப்புத் தொகுப்பிற்குப் பொருந்துகிறது.",
            })
        else:
            failed.append({
                "field": "crop_type",
                "rule_en": f"Crop package specific to {', '.join(allowed_crops)}",
                "rule_ta": f"{', '.join(allowed_crops)} பயிருக்கான சிறப்புத் திட்டம்",
                "detail_en": f"Current crop '{crop}' does not match {', '.join(allowed_crops)}.",
                "detail_ta": f"தற்போதைய பயிர் ({crop}) இத்தொகுப்பிற்குப் பொருந்தாது.",
            })

    # 10. Occupation & Employment Status
    allowed_occ = rules.get("allowed_occupations")
    if allowed_occ:
        occ = profile.get("occupation")
        has_fish = bool(profile.get("has_livestock_or_fisheries")) and any("Fish" in o for o in allowed_occ)
        if not occ and not has_fish:
            missing.append({
                "field": "occupation",
                "prompt_en": f"Specify your occupation (Eligible: {', '.join(allowed_occ)}).",
                "prompt_ta": "உங்கள் தொழிலைக் குறிப்பிடவும்.",
            })
        elif has_fish or (occ in allowed_occ):
            satisfied.append({
                "field": "occupation",
                "detail_en": f"Occupation '{occ or 'Fisheries/Allied'}' matches eligible trades.",
                "detail_ta": f"தொழில் தகுதி ({occ or 'மீன்வளம்'}) பூர்த்தி செய்யப்பட்டுள்ளது.",
            })
        else:
            failed.append({
                "field": "occupation",
                "rule_en": f"Occupation must be among: {', '.join(allowed_occ)}",
                "rule_ta": "குறிப்பிட்ட தொழில் பிரிவினருக்கு மட்டும்",
                "detail_en": f"Occupation '{occ}' is outside {', '.join(allowed_occ)}.",
                "detail_ta": f"தொழில் ({occ}) இத்திட்டப் பட்டியலில் இல்லை.",
            })

    allowed_emp = rules.get("allowed_employment_statuses")
    if allowed_emp:
        emp = profile.get("employment_status")
        if not emp:
            missing.append({
                "field": "employment_status",
                "prompt_en": f"Specify employment status ({', '.join(allowed_emp)}).",
                "prompt_ta": "வேலைவாய்ப்பு நிலையைக் குறிப்பிடவும்.",
            })
        elif emp not in allowed_emp:
            failed.append({
                "field": "employment_status",
                "rule_en": f"Requires employment status: {', '.join(allowed_emp)}",
                "rule_ta": "குறிப்பிட்ட வேலைவாய்ப்பு நிலை தேவை",
                "detail_en": f"Employment status '{emp}' does not match {', '.join(allowed_emp)}.",
                "detail_ta": f"வேலைவாய்ப்பு நிலை ({emp}) பொருந்தவில்லை.",
            })
        else:
            satisfied.append({
                "field": "employment_status",
                "detail_en": f"Employment status '{emp}' qualifies.",
                "detail_ta": f"வேலைவாய்ப்பு நிலை ({emp}) தகுதி பெறுகிறது.",
            })

    # 11. Minimum Educational Qualification
    min_edu = rules.get("min_education_level")
    if min_edu:
        user_edu = profile.get("education_level")
        req_rank = _edu_level_to_rank(min_edu)
        usr_rank = _edu_level_to_rank(user_edu)
        if usr_rank < 0:
            missing.append({
                "field": "education_level",
                "prompt_en": f"Select educational qualification (Minimum required: {min_edu}).",
                "prompt_ta": f"கல்வித் தகுதியைக் குறிப்பிடவும் (குறைந்தபட்சம்: {min_edu}).",
            })
        elif usr_rank < req_rank:
            failed.append({
                "field": "education_level",
                "rule_en": f"Minimum educational qualification required: {min_edu}",
                "rule_ta": f"குறைந்தபட்ச கல்வித் தகுதி: {min_edu}",
                "detail_en": f"Qualification '{user_edu}' is below required '{min_edu}'.",
                "detail_ta": f"உங்கள் கல்வித் தகுதி ({user_edu}) குறைந்தபட்சத் தகுதியை விடக் குறைவு.",
            })
        else:
            satisfied.append({
                "field": "education_level",
                "detail_en": f"Education '{user_edu}' meets minimum '{min_edu}'.",
                "detail_ta": f"கல்வித் தகுதி ({user_edu}) பூர்த்தி செய்யப்பட்டுள்ளது.",
            })

    # 12. Ration card category
    allowed_rc = rules.get("allowed_ration_cards")
    if allowed_rc:
        rc = profile.get("ration_card_type")
        if not rc:
            missing.append({
                "field": "ration_card_type",
                "prompt_en": f"Select Smart Ration Card type (Eligible: {', '.join(allowed_rc)}).",
                "prompt_ta": f"ஸ்மார்ட் குடும்ப அட்டை வகையைத் தேர்ந்தெடுக்கவும் ({', '.join(allowed_rc)}).",
            })
        elif rc not in allowed_rc:
            failed.append({
                "field": "ration_card_type",
                "rule_en": f"Requires Smart Ration Card category in {', '.join(allowed_rc)}",
                "rule_ta": f"குடும்ப அட்டை வகை ({', '.join(allowed_rc)}) தேவை",
                "detail_en": f"Ration card '{rc}' is not eligible.",
                "detail_ta": f"குடும்ப அட்டை வகை ({rc}) பொருந்தவில்லை.",
            })
        else:
            satisfied.append({
                "field": "ration_card_type",
                "detail_en": f"Smart Ration Card '{rc}' qualifies.",
                "detail_ta": f"ஸ்மார்ட் குடும்ப அட்டை ({rc}) தகுதி பெறுகிறது.",
            })

    # 13. Housing status
    allowed_housing = rules.get("allowed_housing_statuses")
    if allowed_housing:
        h_status = profile.get("housing_status")
        if not h_status:
            missing.append({
                "field": "housing_status",
                "prompt_en": f"Specify current housing condition ({', '.join(allowed_housing)}).",
                "prompt_ta": "தற்போதைய வீட்டின் நிலையைக் குறிப்பிடவும்.",
            })
        elif h_status not in allowed_housing:
            failed.append({
                "field": "housing_status",
                "rule_en": f"Targeted at households currently in {', '.join(allowed_housing)}",
                "rule_ta": "குடிசை / வாடகை / வீடற்ற குடும்பங்களுக்கான திட்டம்",
                "detail_en": f"Current housing '{h_status}' does not qualify for housing construction grant.",
                "detail_ta": f"தற்போதைய வீட்டின் நிலை ({h_status}) இத்திட்டத்திற்குப் பொருந்தாது.",
            })
        else:
            satisfied.append({
                "field": "housing_status",
                "detail_en": f"Housing condition '{h_status}' qualifies for housing assistance.",
                "detail_ta": f"வீட்டின் நிலை ({h_status}) வீட்டு வசதி மானியத்திற்குத் தகுதி பெறுகிறது.",
            })

    # 14. Special Tamil Nadu statutory flags (Govt school 6-12, First-Gen Graduate, Girl Child, Pregnancy)
    if rules.get("requires_govt_school"):
        if profile.get("is_government_school_student"):
            satisfied.append({
                "field": "is_government_school_student",
                "detail_en": "Studied in Tamil Nadu Government / eligible Tamil-medium aided school (Classes 6–12).",
                "detail_ta": "அரசுப் பள்ளியில் (6-12 வகுப்பு) பயின்ற தகுதி உறுதி செய்யப்பட்டது.",
            })
        else:
            conditional_notes.append({
                "field": "is_government_school_student",
                "note_en": "Requires Class 6–12 schooling in a TN Government or Tamil-medium aided school (verified via EMIS).",
                "note_ta": "6 முதல் 12-ஆம் வகுப்பு வரை அரசு / தமிழ்வழி அரசு உதவிபெறும் பள்ளியில் பயின்றிருக்க வேண்டும்.",
            })

    if rules.get("requires_first_gen_graduate"):
        if profile.get("is_first_generation_graduate"):
            satisfied.append({
                "field": "is_first_generation_graduate",
                "detail_en": "First-generation graduate household confirmed.",
                "detail_ta": "முதல் தலைமுறை பட்டதாரி தகுதி உறுதி செய்யப்பட்டது.",
            })
        else:
            conditional_notes.append({
                "field": "is_first_generation_graduate",
                "note_en": "Applicable only if no sibling or parent in the family is already a graduate.",
                "note_ta": "குடும்பத்தில் இதுவரை யாரும் பட்டதாரியாக இல்லாத நிலையில் மட்டும் பொருந்தும்.",
            })

    if rules.get("requires_girl_child"):
        if profile.get("has_girl_child"):
            satisfied.append({
                "field": "has_girl_child",
                "detail_en": "Household has girl child beneficiary.",
                "detail_ta": "குடும்பத்தில் பெண் குழந்தை உள்ளார்.",
            })
        else:
            failed.append({
                "field": "has_girl_child",
                "rule_en": "Requires 1 or 2 girl children in the household",
                "rule_ta": "பெண் குழந்தைகள் உள்ள குடும்பங்களுக்கு மட்டும்",
                "detail_en": "Profile does not indicate a girl child in the household.",
                "detail_ta": "பெண் குழந்தை விவரம் இல்லை.",
            })

    if rules.get("requires_pregnant_or_lactating"):
        if profile.get("is_pregnant_or_lactating"):
            satisfied.append({
                "field": "is_pregnant_or_lactating",
                "detail_en": "Pregnant / lactating mother status confirmed.",
                "detail_ta": "கர்ப்பிணி / பாலூட்டும் தாய் தகுதி உறுதி செய்யப்பட்டது.",
            })
        else:
            failed.append({
                "field": "is_pregnant_or_lactating",
                "rule_en": "Exclusively for pregnant or lactating mothers",
                "rule_ta": "கர்ப்பிணி மற்றும் பாலூட்டும் தாய்மார்களுக்கு மட்டும்",
                "detail_en": "Applicant is not marked as pregnant or lactating.",
                "detail_ta": "மகப்பேறு நிலை குறிப்பிடப்படவில்லை.",
            })

    # Determine final deterministic eligibility classification
    if failed:
        status_label = "Ineligible"
    elif missing:
        status_label = "Requires Additional Information"
    elif conditional_notes or app_status == "Seasonal":
        status_label = "Potentially Eligible"
    else:
        status_label = "Eligible"

    total_checks = len(satisfied) + len(failed) + len(missing) + len(conditional_notes)
    rule_compliance_ratio = (len(satisfied) / total_checks) if total_checks > 0 else 1.0

    return {
        "eligibility_status": status_label,
        "satisfied_conditions": satisfied,
        "failed_conditions": failed,
        "missing_information": missing,
        "conditional_notes": conditional_notes,
        "rule_compliance_ratio": round(rule_compliance_ratio, 4),
    }
