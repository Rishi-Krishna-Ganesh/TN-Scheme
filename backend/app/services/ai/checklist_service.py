"""
Smart Document Checklist Generator.
Filters and enriches ONLY documents genuinely required for a given scheme and citizen profile,
mapping each document to its Tamil name, issuing authority in Tamil Nadu, and preparation guidance.
"""
from typing import Any, Dict, List

DOCUMENT_METADATA_CATALOG: List[Dict[str, Any]] = [
    {
        "keywords": ["aadhaar", "photo id", "identity proof", "voter id"],
        "canonical_en": "Identity Proof (Aadhaar / Voter ID / Govt Photo ID)",
        "canonical_ta": "அடையாளச் சான்று (ஆதார் / வாக்காளர் அட்டை / அரசு புகைப்பட அடையாள அட்டை)",
        "issuing_authority": "UIDAI / Election Commission / e-Sevai",
        "how_to_obtain": "Use existing Voter ID, Driving Licence, or Aadhaar card (Note: Aadhaar number is NOT collected by this prototype).",
    },
    {
        "keywords": ["ration card"],
        "canonical_en": "Tamil Nadu Smart Ration Card (Family Card)",
        "canonical_ta": "தமிழ்நாடு ஸ்மார்ட் குடும்ப அட்டை",
        "issuing_authority": "Civil Supplies & Consumer Protection Dept. (tnpds.gov.in)",
        "how_to_obtain": "Download digital copy or apply via tnpds.gov.in / Taluk Supply Office.",
    },
    {
        "keywords": ["income certificate"],
        "canonical_en": "Income Certificate",
        "canonical_ta": "வருமானச் சான்றிதழ்",
        "issuing_authority": "Revenue Tahsildar / Zonal Deputy Tahsildar via e-Sevai (tnesevai.tn.gov.in)",
        "how_to_obtain": "Apply at nearest e-Sevai centre with Smart Ration Card and salary/VAO report (valid for 1 year).",
    },
    {
        "keywords": ["community certificate", "minority"],
        "canonical_en": "Community / Minority Certificate",
        "canonical_ta": "சாதிச் சான்றிதழ் / சிறுபான்மையினர் சான்றிதழ்",
        "issuing_authority": "Revenue Tahsildar / RDO via tnesevai.tn.gov.in",
        "how_to_obtain": "Permanent digitally signed certificate downloadable via e-Sevai CAN number.",
    },
    {
        "keywords": ["nativity", "residence"],
        "canonical_en": "Nativity / Residence Certificate",
        "canonical_ta": "பிறப்பிடச் சான்றிதழ் / இருப்பிடச் சான்றிதழ்",
        "issuing_authority": "Revenue Tahsildar via e-Sevai",
        "how_to_obtain": "Apply at e-Sevai centre with Ration Card / School Transfer Certificate.",
    },
    {
        "keywords": ["bank passbook", "bank account"],
        "canonical_en": "Bank Passbook (First Page with IFSC & DBT Linkage)",
        "canonical_ta": "வங்கி கணக்குப் புத்தகம் (IFSC மற்றும் நேரடி மானிய இணைப்புடன்)",
        "issuing_authority": "Nationalized / Cooperative / Post Office Bank Branch",
        "how_to_obtain": "Ensure NPCI Direct Benefit Transfer (DBT) seeding is active at your home branch.",
    },
    {
        "keywords": ["chitta", "adangal", "patta", "fmb", "land"],
        "canonical_en": "Land Records (Patta, Chitta, Current Adangal / FMB Sketch)",
        "canonical_ta": "நில ஆவணங்கள் (பட்டா, சிட்டா, அடங்கல் மற்றும் FMB வரைபடம்)",
        "issuing_authority": "Tamil Nilam / e-Services (eservices.tn.gov.in) & Village Administrative Officer (VAO)",
        "how_to_obtain": "Download Patta/Chitta online at eservices.tn.gov.in; obtain seasonal crop Adangal from VAO.",
    },
    {
        "keywords": ["udid", "disability"],
        "canonical_en": "UDID Card & Benchmark Disability Medical Certificate",
        "canonical_ta": "மாற்றுத்திறனாளி தேசிய அடையாள அட்டை மற்றும் UDID சான்றிதழ்",
        "issuing_authority": "District Government Medical Board & DDAWO (swavlambancard.gov.in)",
        "how_to_obtain": "Register on swavlambancard.gov.in or District Differently Abled Welfare Office.",
    },
    {
        "keywords": ["marksheet", "bonafide", "degree", "emis", "umis", "transfer certificate", "8th", "sslc"],
        "canonical_en": "Educational Certificates (Marksheets / TC / Institution Bonafide / EMIS-UMIS ID)",
        "canonical_ta": "கல்விச் சான்றிதழ்கள் (மதிப்பெண் சான்றிதழ் / மாற்றுச் சான்றிதழ் / EMIS-UMIS எண்)",
        "issuing_authority": "School Headmaster / College Principal / University",
        "how_to_obtain": "Obtain current academic year Bonafide & EMIS/UMIS number from institution office.",
    },
    {
        "keywords": ["first generation graduate", "first graduate"],
        "canonical_en": "First Generation Graduate Certificate",
        "canonical_ta": "முதல் தலைமுறை பட்டதாரி சான்றிதழ்",
        "issuing_authority": "Tahsildar via tnesevai.tn.gov.in",
        "how_to_obtain": "Apply via e-Sevai with self-declaration and education details of parents & siblings.",
    },
    {
        "keywords": ["widow", "desert", "death certificate", "destitute"],
        "canonical_en": "Widow / Destitute Woman Certificate",
        "canonical_ta": "விதவைச் சான்றிதழ் / ஆதரவற்ற பெண் சான்றிதழ்",
        "issuing_authority": "Tahsildar / Revenue Divisional Officer via e-Sevai",
        "how_to_obtain": "Apply via e-Sevai attaching spouse death certificate or legal desertion proof.",
    },
    {
        "keywords": ["picme", "anc"],
        "canonical_en": "PICME Pregnancy Registration ID & Mother-Child Health Card",
        "canonical_ta": "PICME மகப்பேறு பதிவு எண் மற்றும் தாய்-சேய் நல அட்டை",
        "issuing_authority": "Village Health Nurse (VHN) / Primary Health Centre (picme.tn.gov.in)",
        "how_to_obtain": "Register free at local Govt Primary Health Centre or online at picme.tn.gov.in.",
    },
    {
        "keywords": ["project", "quotation", "dpr"],
        "canonical_en": "Business Project Proposal & GST Supplier Quotation",
        "canonical_ta": "தொழில் திட்ட அறிக்கை மற்றும் இயந்திர விலைப்புள்ளி (Quotation)",
        "issuing_authority": "Applicant / District Industries Centre (DIC) Helpdesk",
        "how_to_obtain": "Use free template from District Industries Centre (DIC) or TAHDCO facilitation desk.",
    },
]


def generate_scheme_document_checklist(
    scheme: Dict[str, Any],
    profile: Dict[str, Any] | None = None,
) -> List[Dict[str, Any]]:
    """
    Produces an exact, non-bloated checklist for a single scheme, filtering out optional conditional
    certificates that do not apply to the citizen's profile (e.g., skipping SC/ST Community Certificate
    on a general machinery scheme when citizen is General category and not claiming special slab).
    """
    raw_docs: List[str] = scheme.get("required_documents") or []
    profile = profile or {}
    checklist: List[Dict[str, Any]] = []

    user_cat = profile.get("social_category")
    is_widow = (profile.get("marital_status") in ("Widowed", "Deserted", "Divorced")) or bool(
        profile.get("is_widow_or_destitute")
    )

    for doc_str in raw_docs:
        low = doc_str.lower()

        # Smart profile filtering for conditional documents ("if SC/ST", "if applicable")
        if ("if sc/st" in low or "for additional subsidy" in low) and user_cat in ("General", "Prefer Not to Say"):
            continue
        if "if applicable" in low and "widow" in low and profile.get("marital_status") == "Married" and not is_widow:
            continue

        matched_meta = None
        for meta in DOCUMENT_METADATA_CATALOG:
            if any(k in low for k in meta["keywords"]):
                matched_meta = meta
                break

        checklist.append({
            "document_name_en": doc_str,
            "document_name_ta": matched_meta["canonical_ta"] if matched_meta else doc_str,
            "canonical_category": matched_meta["canonical_en"] if matched_meta else "Scheme Specific Supporting Document",
            "issuing_authority": matched_meta["issuing_authority"] if matched_meta else scheme.get("department", "Concerned Department Office"),
            "how_to_obtain": matched_meta["how_to_obtain"] if matched_meta else "Obtain as specified in the official scheme application form.",
            "mandatory": "if " not in low and "optional" not in low,
        })

    return checklist


def generate_consolidated_checklist(
    schemes: List[Dict[str, Any]],
    profile: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    """Deduplicates required documents across multiple recommended/saved schemes."""
    consolidated: Dict[str, Dict[str, Any]] = {}
    per_scheme: List[Dict[str, Any]] = []

    for s in schemes:
        items = generate_scheme_document_checklist(s, profile)
        per_scheme.append({
            "scheme_id": s.get("id"),
            "scheme_code": s.get("scheme_code"),
            "name_en": s.get("name_en"),
            "name_ta": s.get("name_ta"),
            "documents": items,
        })
        for item in items:
            key = item["canonical_category"]
            if key not in consolidated:
                consolidated[key] = {
                    "canonical_category": key,
                    "document_name_ta": item["document_name_ta"],
                    "issuing_authority": item["issuing_authority"],
                    "how_to_obtain": item["how_to_obtain"],
                    "needed_for_schemes": [],
                }
            if s.get("scheme_code") not in consolidated[key]["needed_for_schemes"]:
                consolidated[key]["needed_for_schemes"].append(s.get("scheme_code"))

    dedup_list = sorted(
        consolidated.values(),
        key=lambda x: len(x["needed_for_schemes"]),
        reverse=True,
    )
    return {
        "total_unique_documents": len(dedup_list),
        "total_schemes_covered": len(schemes),
        "consolidated_documents": dedup_list,
        "per_scheme_checklists": per_scheme,
    }
