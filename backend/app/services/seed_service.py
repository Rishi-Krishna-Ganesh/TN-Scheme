"""
Idempotent database seeding service:
- Loads all 70 verified Tamil Nadu State & Central schemes
- Loads all 8 official government sources
- Creates ready-to-demo Admin, Verifier, and Citizen accounts with realistic profiles
- Creates initial verification audit trail & staged updates for the Admin Approval Workflow demo
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from sqlalchemy.orm import Session

from app.core.security import encrypt_pii, hash_password
from app.models.models import (
    AdminNotification,
    CitizenProfile,
    FamilyMember,
    GovernmentSource,
    RecommendationLog,
    Scheme,
    SchemeVersion,
    StagedSchemeUpdate,
    User,
    VerificationLog,
)

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_json_data(filename: str):
    path = DATA_DIR / filename
    return json.loads(path.read_text(encoding="utf-8"))


def seed_database(db: Session) -> dict:
    created_counts = {"schemes": 0, "sources": 0, "users": 0, "staged": 0}

    # 1. Seed Government Sources
    if db.query(GovernmentSource).count() == 0:
        sources = load_json_data("official_sources.json")
        for src in sources:
            db.add(
                GovernmentSource(
                    name=src["name"],
                    base_url=src["base_url"],
                    department=src["department"],
                    ingestion_method=src["ingestion_method"],
                    robots_compliant=src.get("robots_compliant", True),
                    last_checked_at=datetime.now(timezone.utc),
                    last_http_status=200,
                    health_status=src.get("health_status", "Healthy"),
                    notes=src.get("notes"),
                )
            )
            created_counts["sources"] += 1
        db.commit()

    # 2. Seed Verified Schemes + Version 1 Snapshots + Initial Verification Logs
    if db.query(Scheme).count() == 0:
        schemes_data = load_json_data("verified_schemes.json")
        for item in schemes_data:
            scheme = Scheme(
                scheme_code=item["scheme_code"],
                name_en=item["name_en"],
                name_ta=item["name_ta"],
                description_en=item["description_en"],
                description_ta=item["description_ta"],
                department=item["department"],
                category=item["category"],
                level=item["level"],
                target_beneficiaries=item["target_beneficiaries"],
                eligibility_rules=item["eligibility_rules"],
                benefits_en=item["benefits_en"],
                benefits_ta=item["benefits_ta"],
                subsidy_amount_inr=float(item.get("subsidy_amount_inr", 0)),
                required_documents=item.get("required_documents", []),
                application_procedure_en=item["application_procedure_en"],
                application_procedure_ta=item["application_procedure_ta"],
                official_url=item["official_url"],
                source_url=item["source_url"],
                go_reference=item.get("go_reference"),
                source_published_date=item.get("source_published_date"),
                application_status=item.get("application_status", "Open"),
                verification_status=item.get("verification_status", "Verified"),
                conflict_notes=item.get("conflict_notes"),
                tags=item.get("tags", []),
                version_number=1,
                is_published=True,
            )
            db.add(scheme)
            db.flush()

            db.add(
                SchemeVersion(
                    scheme_id=scheme.id,
                    version_number=1,
                    snapshot_json=item,
                    change_summary=f"Initial verified import from {item['source_url']} ({item.get('go_reference', 'Official Circular')})",
                )
            )
            db.add(
                VerificationLog(
                    scheme_id=scheme.id,
                    previous_status="Pending Verification",
                    new_status=scheme.verification_status,
                    link_reachable=True,
                    http_status_code=200,
                    conflict_detected=(scheme.verification_status == "Conflicting Information"),
                    verification_notes=scheme.conflict_notes or "Cross-verified against department portal and G.O. reference.",
                    source_reference=item.get("go_reference") or item["source_url"],
                    verified_by="System Governance Seeder",
                )
            )
            created_counts["schemes"] += 1
        db.commit()

    # 3. Seed Demo Accounts (Admin, Verifier, and Demo Rural Citizen with Family)
    if db.query(User).count() == 0:
        admin_user = User(
            email="admin@tnschemes.demo.in",
            phone_encrypted=encrypt_pii("9840012345"),
            password_hash=hash_password("Admin@123"),
            full_name="Dr. Senthilkumar IAS (Demo Admin)",
            role="admin",
            preferred_language="en",
        )
        verifier_user = User(
            email="verifier@tnschemes.demo.in",
            phone_encrypted=encrypt_pii("9840054321"),
            password_hash=hash_password("Verifier@123"),
            full_name="Anitha Krishnan (Scheme Verifier)",
            role="verifier",
            preferred_language="ta",
        )
        citizen_user = User(
            email="murugan@citizen.demo.in",
            phone_encrypted=encrypt_pii("9443011223"),
            password_hash=hash_password("Citizen@123"),
            full_name="Murugan S. (Thanjavur Farmer)",
            role="citizen",
            preferred_language="ta",
        )
        db.add_all([admin_user, verifier_user, citizen_user])
        db.flush()
        created_counts["users"] = 3

        sample_profiles = load_json_data("sample_profiles.json")
        first_demo = sample_profiles[0]
        prof = CitizenProfile(user_id=citizen_user.id, **first_demo["profile"])
        db.add(prof)
        db.flush()
        for fm in first_demo["family_members"]:
            db.add(FamilyMember(profile_id=prof.id, **fm))

        # Seed realistic district analytics logs across diverse TN districts
        demo_logs = [
            ("Thanjavur", "Rural", 16, 4, 2, "Agriculture"),
            ("Ramanathapuram", "Rural", 13, 3, 2, "Fisheries"),
            ("Salem", "Rural", 14, 5, 1, "Disability Welfare"),
            ("Viluppuram", "Rural", 18, 4, 2, "Women Empowerment"),
            ("Nilgiris", "Rural", 15, 3, 1, "SC/ST Welfare"),
            ("Chennai", "Urban", 11, 3, 2, "Housing"),
            ("Madurai", "Rural", 14, 4, 2, "Farmers Welfare"),
            ("Coimbatore", "Urban", 10, 4, 1, "Entrepreneurship"),
            ("Tirunelveli", "Rural", 15, 3, 2, "Scholarships"),
            ("Tiruvannamalai", "Rural", 17, 4, 1, "Rural Development"),
            ("Cuddalore", "Rural", 16, 3, 2, "Agriculture"),
            ("Dharmapuri", "Rural", 15, 4, 2, "Animal Husbandry"),
        ]
        for dist, res, elig, pot, req, cat in demo_logs:
            db.add(
                RecommendationLog(
                    district=dist,
                    residence_type=res,
                    eligible_count=elig,
                    potentially_eligible_count=pot,
                    requires_info_count=req,
                    top_category=cat,
                )
            )
        db.commit()

    # 4. Seed Staged Scheme Updates for Human-in-the-Loop Admin Review Demo
    if db.query(StagedSchemeUpdate).count() == 0:
        kanavu_scheme = db.query(Scheme).filter(Scheme.scheme_code == "TN-HOU-047").first()
        evr_scheme = db.query(Scheme).filter(Scheme.scheme_code == "TN-WOM-020").first()
        tn_src = db.query(GovernmentSource).first()

        if kanavu_scheme and tn_src:
            staged_1 = StagedSchemeUpdate(
                scheme_id=kanavu_scheme.id,
                source_id=tn_src.id,
                proposed_data={
                    "subsidy_amount_inr": 350000,
                    "benefits_en": "Rs. 3,50,000 unit construction grant + enhanced Rs. 1,00,000 low-interest cooperative bank top-up loan for roof & sanitary finish.",
                    "go_reference": "G.O. (Ms) No. 70 & Addl. Circular RD&PR 2025",
                    "eligibility_rules": {
                        **kanavu_scheme.eligibility_rules,
                        "max_annual_income": 220000,
                    },
                },
                diff_summary={
                    "eligibility_rules.max_annual_income": {"old": 200000, "new": 220000},
                    "benefits_en": {
                        "old": kanavu_scheme.benefits_en,
                        "new": "Rs. 3,50,000 unit construction grant + enhanced Rs. 1,00,000 low-interest cooperative bank top-up loan for roof & sanitary finish.",
                    },
                },
                change_type="Eligibility & Benefit Revision",
                has_material_eligibility_change=True,
                conflict_flag=False,
                raw_excerpt="Extracted from RD&PR Monitoring Feed: Revised household annual income threshold and cooperative top-up convergence details.",
                source_document_url="https://www.tn.gov.in/schemes.php",
                review_status="Pending",
            )
            db.add(staged_1)
            db.flush()
            db.add(
                AdminNotification(
                    title="Material Eligibility Update Detected: Kalaignarin Kanavu Illam",
                    message="Scheduled source monitor detected an income threshold update (Rs. 2,00,000 -> Rs. 2,20,000). Auto-publish blocked pending human Administrator review.",
                    severity="warning",
                    related_scheme_id=kanavu_scheme.id,
                    related_staged_id=staged_1.id,
                )
            )
            created_counts["staged"] += 1

        if evr_scheme and tn_src:
            staged_2 = StagedSchemeUpdate(
                scheme_id=evr_scheme.id,
                source_id=tn_src.id,
                proposed_data={
                    "verification_status": "Verified",
                    "conflict_notes": "Resolved: Confirmed 8-gram 22-carat gold coin + Rs. 25,000 / Rs. 50,000 grant per Social Welfare G.O. (Ms) No. 79.",
                },
                diff_summary={
                    "verification_status": {"old": "Conflicting Information", "new": "Verified"},
                    "conflict_notes": {
                        "old": evr_scheme.conflict_notes,
                        "new": "Resolved: Confirmed 8-gram 22-carat gold coin + Rs. 25,000 / Rs. 50,000 grant per Social Welfare G.O. (Ms) No. 79.",
                    },
                },
                change_type="Conflict Resolution Verification",
                has_material_eligibility_change=False,
                conflict_flag=True,
                raw_excerpt="G.O. (Ms) No. 79 verification confirms 8g gold coin for Thirumangalyam across all marriage assistance schemes.",
                source_document_url="https://tnsocialwelfare.tn.gov.in/",
                review_status="Pending",
            )
            db.add(staged_2)
            db.flush()
            db.add(
                AdminNotification(
                    title="Source Conflict Review Required: E.V.R. Maniammaiyar Marriage Scheme",
                    message="Discrepancy between district brochure (4g gold) and Social Welfare G.O. (8g gold) staged for Administrator sign-off.",
                    severity="critical",
                    related_scheme_id=evr_scheme.id,
                    related_staged_id=staged_2.id,
                )
            )
            created_counts["staged"] += 1

        db.commit()

    return created_counts
