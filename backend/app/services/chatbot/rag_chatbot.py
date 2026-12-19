"""
Grounded Multilingual (Tamil Unicode + English + Optional Hindi) RAG Chatbot.

STRICT ANTI-HALLUCINATION GUARANTEE:
- Retrieves ONLY from active, database-stored Government Scheme records.
- Never invents scheme names, subsidy figures, eligibility thresholds, or URLs.
- Flags records whose verification_status is 'Conflicting Information' or 'Outdated'.
- Optionally personalizes answers with deterministic rule evaluation when citizen profile exists.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.ai.ml_recommender import INDIC_TOKEN_PATTERN, build_scheme_text_document
from app.services.ai.rule_engine import evaluate_scheme_eligibility

TAMIL_RANGE_RE = re.compile(r"[\u0B80-\u0BFF]")
HINDI_RANGE_RE = re.compile(r"[\u0900-\u097F]")

# Multilingual semantic query expansion bridging Tamil, Hindi & English welfare terminology
MULTILINGUAL_CONCEPT_BRIDGE: List[tuple[List[str], str]] = [
    (["விவசாயி", "விவசாய", "வேளாண்", "பயிர்", "நெல்", "பாசனம்", "किसान", "कृषि", "खेती", "farmer", "agriculture", "crop"],
     "Agriculture Farmers Welfare farmer crop irrigation paddy PM-KISAN KAVIADP விவசாயி வேளாண்மை"),
    (["பெண்", "பெண்கள்", "மகளிர்", "விதவை", "கர்ப்பிணி", "महिला", "विधवा", "women", "rural women", "girl", "widow", "maternity"],
     "Women Empowerment rural women Mahalir Urimai SHG sewing machine widow maternity மகளிர் பெண்"),
    (["மாணவர்", "மாணவி", "கல்லூரி", "பள்ளி", "கல்வி", "உதவித்தொகை", "படிப்பு", "छात्र", "छात्रवृत्ति", "कॉलेज", "scholarship", "college", "student", "education"],
     "Scholarships Education college student Pudhumai Penn Tamil Pudhalvan Post-Matric Pragati கல்வி உதவித்தொகை"),
    (["வேலை", "வேலையில்லா", "வேலைவாய்ப்பற்ற", "பட்டதாரி", "திறன்", "தொழில்", "बेरोजगार", "रोजगार", "स्नातक", "unemployed", "graduate", "job", "skill", "entrepreneur"],
     "Employment Skill Development Entrepreneurship unemployed graduate UYEGP Naan Mudhalvan NEEDS வேலைவாய்ப்பற்ற பட்டதாரி"),
    (["வீடு", "குடிசை", "பட்டா", "வீட்டுமனை", "கனவு இல்லம்", "आवास", "घर", "दस्तावेज", "housing", "house", "hut", "patta"],
     "Housing Kalaignarin Kanavu Illam PMAY concrete house patta வீடு கனவு இல்லம்"),
    (["மாற்றுத்திறனாளி", "ஊனமுற்றோர்", "ஸ்கூட்டர்", "दिव्यांग", "विकलांग", "disability", "differently abled", "handicapped", "udid"],
     "Disability Welfare differently abled maintenance allowance petrol scooter UDID மாற்றுத்திறனாளி"),
    (["முதியோர்", "வயதான", "ஓய்வூதியம்", "பென்ஷன்", "वरिष्ठ नागरिक", "पेंशन", "senior", "old age", "elderly", "pension"],
     "Senior Citizens Social Security old age pension IGNOAPS 1200 முதியோர் ஓய்வூதியம்"),
    (["ஆதிதிராவிடர்", "பழங்குடியினர்", "தாட்கோ", "अनुसूचित जाति", "जनजाति", "sc", "st", "tribal", "tahdco", "dalit"],
     "SC/ST Welfare TAHDCO CM-ARISE Nannilam AABCS Adi Dravidar Tribal ஆதிதிராவிடர் பழங்குடியினர்"),
    (["மீனவர்", "மீன்", "கடல்", "मछुआरा", "fisherman", "fisheries", "coastal", "marine"],
     "Fisheries marine fishermen ban relief PMMSY மீனவர்"),
    (["ஆடு", "மாடு", "கோழி", "கால்நடை", "பால்", "पशुपालन", "goat", "cow", "dairy", "poultry", "livestock"],
     "Animal Husbandry free goats milch cow dairy poultry கால்நடை ஆடு"),
    (["மருத்துவம்", "காப்பீடு", "மருத்துவமனை", "स्वास्थ्य", "बीमा", "health", "hospital", "medical", "insurance"],
     "Healthcare CMCHIS Makkalai Thedi Maruthuvam 5 lakh medical insurance மருத்துவக் காப்பீடு"),
]


def detect_query_language(message: str, requested_lang: str = "auto") -> str:
    if requested_lang in ("en", "ta", "hi"):
        return requested_lang
    if TAMIL_RANGE_RE.search(message):
        return "ta"
    if HINDI_RANGE_RE.search(message):
        return "hi"
    return "en"


def detect_query_intent(message: str) -> str:
    low = message.lower()
    if any(w in low for w in ["document", "certificate", "proof", "ஆவண", "சான்றிதழ்", "என்ன தேவை", "दस्तावेज", "प्रमाण पत्र"]):
        return "documents"
    if any(w in low for w in ["eligib", "qualify", "who can", "age", "income", "தகுதி", "யார் விண்ணப்பிக்க", "पात्रता"]):
        return "eligibility"
    if any(w in low for w in ["how to apply", "where to apply", "portal", "procedure", "எப்படி விண்ணப்பிக்க", "இணையதளம்", "कैसे आवेदन"]):
        return "procedure"
    if any(w in low for w in ["benefit", "amount", "subsidy", "how much", "மானியம்", "எவ்வளவு", "பயன்", "உதவிகள்", "लाभ", "राशि"]):
        return "benefits"
    return "discovery"


def expand_multilingual_query(message: str) -> str:
    low = message.lower()
    expansions = [message]
    for triggers, expansion in MULTILINGUAL_CONCEPT_BRIDGE:
        if any(t in low for t in triggers):
            expansions.append(expansion)
    return " ".join(expansions)


GENERIC_QUERY_STOPWORDS = {
    "scheme", "schemes", "subsidy", "subsidies", "government", "govt", "tamil", "nadu",
    "central", "state", "india", "yojana", "thittam", "programme", "program", "portal",
    "apply", "benefit", "benefits", "help", "support", "what", "which", "are", "for", "the",
    "திட்டம்", "திட்டங்கள்", "அரசு", "மானியம்", "உதவி", "என்ன", "என்னென்ன", "உள்ளன",
    "योजना", "योजनाएं", "सरकार", "सब्सिडी",
}


class GroundedSchemeRAGChatbot:
    def __init__(self) -> None:
        self._vectorizer: Optional[TfidfVectorizer] = None
        self._matrix = None
        self._scheme_codes: List[str] = []

    def _ensure_index(self, schemes: List[Dict[str, Any]]) -> None:
        codes = [s["scheme_code"] for s in schemes]
        if self._vectorizer is None or codes != self._scheme_codes:
            self._vectorizer = TfidfVectorizer(
                token_pattern=INDIC_TOKEN_PATTERN,
                ngram_range=(1, 2),
                max_features=4500,
                sublinear_tf=True,
            )
            docs = [
                build_scheme_text_document(s) + " " + " ".join(s.get("required_documents") or [])
                for s in schemes
            ]
            self._matrix = self._vectorizer.fit_transform(docs)
            self._scheme_codes = codes

    def answer(
        self,
        message: str,
        schemes: List[Dict[str, Any]],
        requested_language: str = "auto",
        citizen_profile: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        lang = detect_query_language(message, requested_language)
        intent = detect_query_intent(message)

        # Exclude Archived schemes from active citizen recommendations
        active_schemes = [
            s for s in schemes if s.get("verification_status") != "Archived"
        ]
        if not active_schemes:
            return {
                "language": lang,
                "intent": intent,
                "answer": "No verified government schemes are currently loaded in the database.",
                "referenced_schemes": [],
                "suggested_questions": self._suggested_prompts(lang),
            }

        self._ensure_index(active_schemes)
        expanded = expand_multilingual_query(message)
        analyzer = self._vectorizer.build_analyzer()
        meaningful_vocab_hits = [
            tok for tok in analyzer(expanded)
            if tok in self._vectorizer.vocabulary_ and tok not in GENERIC_QUERY_STOPWORDS
        ]
        q_vec = self._vectorizer.transform([expanded])
        sims = cosine_similarity(q_vec, self._matrix)[0] if meaningful_vocab_hits else np.zeros(len(active_schemes))

        # Boost rural schemes slightly if user explicitly mentions rural / கிராமப்புற / ग्रामीण
        low_msg = message.lower()
        asks_rural = any(k in low_msg for k in ["rural", "village", "கிராம", "ஊரக", "ग्रामीण"])
        scored_indices = []
        for idx, base_sim in enumerate(sims):
            boost = 0.0
            s = active_schemes[idx]
            rules = s.get("eligibility_rules") or {}
            if asks_rural and "Rural" in (rules.get("allowed_residence") or []):
                boost += 0.06
            if s.get("verification_status") == "Verified":
                boost += 0.02
            scored_indices.append((idx, float(base_sim) + boost, float(base_sim)))

        scored_indices.sort(key=lambda x: x[1], reverse=True)
        top_matches = [item for item in scored_indices[:4] if item[2] >= 0.11]

        if not top_matches:
            no_match_msg = {
                "en": (
                    "I could not find a verified Tamil Nadu or Central Government scheme matching that exact query in our verified database. "
                    "To prevent misinformation, I never fabricate schemes or eligibility rules. Try asking about farmers, rural women, "
                    "college scholarships, housing assistance, unemployed graduates, senior citizens, or disability welfare."
                ),
                "ta": (
                    "உங்கள் கேள்விக்குப் பொருந்தக்கூடிய சரிபார்க்கப்பட்ட தமிழ்நாடு அல்லது மத்திய அரசுத் திட்டம் எமது தரவுத்தளத்தில் கண்டறியப்படவில்லை. "
                    "தவறான தகவல்களைத் தவிர்க்க உறுதிப்படுத்தப்படாத திட்டங்களை நான் உருவாக்குவதில்லை. விவசாயிகள், கிராமப்புற பெண்கள், "
                    "கல்லூரி உதவித்தொகை, வீடு கட்டும் திட்டம், வேலைவாய்ப்பற்ற பட்டதாரிகள் அல்லது முதியோர் ஓய்வூதியம் குறித்துக் கேட்கலாம்."
                ),
                "hi": (
                    "हमारे सत्यापित डेटाबेस में इस प्रश्न से मेल खाती कोई तमिलनाडु या केंद्र सरकार की योजना नहीं मिली। "
                    "गलत जानकारी से बचने के लिए यह सहायक कभी भी काल्पनिक योजना या नियम नहीं बनाता। कृपया किसान, ग्रामीण महिला, छात्रवृत्ति, आवास या रोजगार योजनाओं के बारे में पूछें।"
                ),
            }
            return {
                "language": lang,
                "intent": intent,
                "answer": no_match_msg[lang],
                "referenced_schemes": [],
                "suggested_questions": self._suggested_prompts(lang),
            }

        referenced = []
        lines: List[str] = []

        if lang == "ta":
            header_map = {
                "documents": "சரிபார்க்கப்பட்ட அரசுத் திட்ட ஆவணத் தேவைகள்:",
                "eligibility": "சரிபார்க்கப்பட்ட தகுதி விதிகள் மற்றும் திட்டங்கள்:",
                "benefits": "சரிபார்க்கப்பட்ட அரசுத் திட்டப் பயன்கள் மற்றும் மானிய விவரங்கள்:",
                "procedure": "அதிகாரப்பூர்வ விண்ணப்ப வழிமுறைகள்:",
                "discovery": "உங்கள் கேள்விக்குப் பொருந்தக்கூடிய சரிபார்க்கப்பட்ட அரசுத் திட்டங்கள்:",
            }
            lines.append(header_map[intent])
        elif lang == "hi":
            lines.append("सत्यापित सरकारी डेटाबेस के आधार पर संबंधित तमिलनाडु एवं केंद्र सरकार की योजनाएं:")
        else:
            header_map_en = {
                "documents": "Verified Required Documents from Official Scheme Guidelines:",
                "eligibility": "Verified Eligibility Conditions & Matching Schemes:",
                "benefits": "Verified Benefits & Subsidy Details:",
                "procedure": "Official Application Procedures & Portals:",
                "discovery": "Verified Tamil Nadu & Central Government Schemes matching your query:",
            }
            lines.append(header_map_en[intent])

        for rank, (idx, _, raw_sim) in enumerate(top_matches, start=1):
            s = active_schemes[idx]
            personal_status = None
            if citizen_profile:
                personal_status = evaluate_scheme_eligibility(citizen_profile, s)["eligibility_status"]

            docs_list = ", ".join(s.get("required_documents") or [])
            ver_badge = s.get("verification_status", "Verified")
            ver_note = ""
            if ver_badge != "Verified":
                ver_note = f" [Note: Status is '{ver_badge}' — verify latest G.O. on portal]"

            if lang == "ta":
                status_ta_map = {
                    "Eligible": "உங்கள் சுயவிவரப்படி: தகுதியுடையவர்",
                    "Potentially Eligible": "உங்கள் சுயவிவரப்படி: தகுதி பெற வாய்ப்புள்ளது",
                    "Requires Additional Information": "உங்கள் சுயவிவரப்படி: கூடுதல் விவரம் தேவை",
                    "Ineligible": "உங்கள் சுயவிவரப்படி: தகுதி விதி பொருந்தவில்லை",
                }
                p_tag = f" | {status_ta_map.get(personal_status, '')}" if personal_status else ""
                lines.append(
                    f"\n{rank}. {s['name_ta']} ({s['name_en']}) — [{s['level']} அரசு | {ver_badge}{p_tag}]"
                )
                lines.append(f"   • பயன்கள்: {s['benefits_ta']}")
                if intent == "documents" or rank <= 2:
                    lines.append(f"   • தேவையான ஆவணங்கள்: {docs_list}")
                if intent == "procedure":
                    lines.append(f"   • விண்ணப்பிக்கும் முறை: {s['application_procedure_ta']}")
                lines.append(f"   • அரசாணை / ஆதாரம்: {s.get('go_reference') or s['source_url']} | இணையதளம்: {s['official_url']}")
            elif lang == "hi":
                p_tag = f" | आपकी पात्रता स्थिति: {personal_status}" if personal_status else ""
                lines.append(
                    f"\n{rank}. {s['name_en']} ({s['name_ta']}) — [{s['level']} योजना | {ver_badge}{p_tag}]"
                )
                lines.append(f"   • मुख्य लाभ: {s['benefits_en']}")
                lines.append(f"   • आवश्यक दस्तावेज: {docs_list}")
                lines.append(f"   • आधिकारिक पोर्टल: {s['official_url']} ({s.get('go_reference') or 'Official Source'})")
            else:
                p_tag = f" | Your Profile Status: {personal_status}" if personal_status else ""
                lines.append(
                    f"\n{rank}. {s['name_en']} ({s['name_ta']}) — [{s['level']} Scheme | {ver_badge}{p_tag}]{ver_note}"
                )
                lines.append(f"   • Benefits: {s['benefits_en']}")
                if intent in ("documents", "eligibility") or rank <= 2:
                    lines.append(f"   • Target & Rules: {s['target_beneficiaries']}")
                    lines.append(f"   • Required Documents: {docs_list}")
                if intent == "procedure":
                    lines.append(f"   • How to Apply: {s['application_procedure_en']}")
                lines.append(f"   • Official Portal: {s['official_url']} (Ref: {s.get('go_reference') or s['source_url']})")

            referenced.append({
                "id": s.get("id"),
                "scheme_code": s["scheme_code"],
                "name_en": s["name_en"],
                "name_ta": s["name_ta"],
                "category": s["category"],
                "level": s["level"],
                "subsidy_amount_inr": s.get("subsidy_amount_inr", 0),
                "official_url": s["official_url"],
                "verification_status": ver_badge,
                "personal_eligibility_status": personal_status,
                "retrieval_confidence": round(min(raw_sim * 2.5, 0.99), 2),
            })

        disclaimer_map = {
            "en": "\n\nNote: Information is retrieved strictly from verified government records. Final approval rests with the concerned department.",
            "ta": "\n\nகுறிப்பு: இத்தகவல்கள் சரிபார்க்கப்பட்ட அரசு ஆதாரங்களிலிருந்து மட்டுமே வழங்கப்படுகின்றன. இறுதி ஒப்புதல் சம்பந்தப்பட்ட அரசுத் துறையைச் சார்ந்தது.",
            "hi": "\n\nनोट: यह जानकारी केवल सत्यापित सरकारी स्रोतों से ली गई है। अंतिम पात्रता निर्णय संबंधित सरकारी विभाग द्वारा किया जाता है।",
        }
        lines.append(disclaimer_map[lang])

        return {
            "language": lang,
            "intent": intent,
            "answer": "\n".join(lines),
            "referenced_schemes": referenced,
            "suggested_questions": self._suggested_prompts(lang),
        }

    @staticmethod
    def _suggested_prompts(lang: str) -> List[str]:
        if lang == "ta":
            return [
                "விவசாயிகளுக்கு என்னென்ன அரசுத் திட்டங்கள் உள்ளன?",
                "கிராமப்புற பெண்களுக்கு என்ன திட்டங்கள் உள்ளன?",
                "கல்லூரி மாணவர்களுக்கு என்ன கல்வி உதவித்தொகை கிடைக்கும்?",
                "வேலைவாய்ப்பற்ற பட்டதாரிக்கு என்ன உதவிகள் கிடைக்கும்?",
                "வீடு கட்டும் திட்டத்திற்கு என்ன ஆவணங்கள் தேவை?",
            ]
        if lang == "hi":
            return [
                "किसानों के लिए कौन सी योजनाएं उपलब्ध हैं?",
                "ग्रामीण महिलाओं के लिए कौन सी योजनाएं हैं?",
                "आवास सहायता के लिए कौन से दस्तावेज आवश्यक हैं?",
            ]
        return [
            "Which schemes are available for farmers?",
            "What benefits can an unemployed graduate receive?",
            "What schemes are available for rural women?",
            "What scholarships may a college student qualify for?",
            "What documents are required for housing assistance?",
        ]


chatbot_singleton = GroundedSchemeRAGChatbot()
