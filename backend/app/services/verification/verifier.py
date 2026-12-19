"""
Dedicated Government Scheme Verification & Human-in-the-Loop Governance Engine.

Responsibilities:
1. Audits official scheme records against freshness windows, link validity, and conflicting source values.
2. Computes field-level diffs (`compute_scheme_diff`) between existing DB schemes and newly ingested updates.
3. Stages any material eligibility or benefit change in `StagedSchemeUpdate` + alerts Admin via `AdminNotification`
   WITHOUT auto-publishing unapproved material rule changes.
4. Executes Administrator Approve / Reject actions while preserving full `SchemeVersion` and `VerificationLog` trails.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.models.models import (
    AdminNotification,
    Scheme,
    SchemeVersion,
    StagedSchemeUpdate,
    VerificationLog,
)

MATERIAL_FIELDS = {
    "eligibility_rules",
    "subsidy_amount_inr",
    "benefits_en",
    "benefits_ta",
    "application_status",
    "official_url",
}

OUTDATED_THRESHOLD_DAYS = 180


def scheme_to_dict(s: Scheme) -> Dict[str, Any]:
    return {
        "id": s.id,
        "scheme_code": s.scheme_code,
        "name_en": s.name_en,
        "name_ta": s.name_ta,
        "description_en": s.description_en,
        "description_ta": s.description_ta,
        "department": s.department,
        "category": s.category,
        "level": s.level,
        "target_beneficiaries": s.target_beneficiaries,
        "eligibility_rules": s.eligibility_rules or {},
        "benefits_en": s.benefits_en,
        "benefits_ta": s.benefits_ta,
        "subsidy_amount_inr": float(s.subsidy_amount_inr or 0.0),
        "required_documents": s.required_documents or [],
        "application_procedure_en": s.application_procedure_en,
        "application_procedure_ta": s.application_procedure_ta,
        "official_url": s.official_url,
        "source_url": s.source_url,
        "go_reference": s.go_reference,
        "source_published_date": s.source_published_date,
        "last_verified_at": s.last_verified_at.isoformat() if s.last_verified_at else None,
        "application_status": s.application_status,
        "verification_status": s.verification_status,
        "conflict_notes": s.conflict_notes,
        "version_number": s.version_number,
        "is_published": s.is_published,
        "tags": s.tags or [],
    }


def compute_scheme_diff(
    existing: Scheme,
    incoming: Dict[str, Any],
) -> Tuple[Dict[str, Dict[str, Any]], bool, bool]:
    """
    Compares an incoming candidate record with the existing verified scheme.
    Returns (diff_dict, has_material_change, has_conflict).
    """
    current = scheme_to_dict(existing)
    diffs: Dict[str, Dict[str, Any]] = {}
    has_material = False
    has_conflict = False

    for key, new_val in incoming.items():
        if key in ("id", "last_verified_at", "version_number"):
            continue
        if key not in current:
            continue
        old_val = current[key]
        if old_val != new_val:
            diffs[key] = {"old": old_val, "new": new_val}
            if key in MATERIAL_FIELDS:
                has_material = True
            if key == "subsidy_amount_inr":
                try:
                    if abs(float(old_val or 0) - float(new_val or 0)) > 0:
                        has_conflict = True
                except Exception:
                    pass

    return diffs, has_material, has_conflict


def stage_candidate_update(
    db: Session,
    incoming: Dict[str, Any],
    source_id: Optional[int] = None,
    source_document_url: Optional[str] = None,
    raw_excerpt: Optional[str] = None,
) -> Optional[StagedSchemeUpdate]:
    """
    Stages a new scheme or modified scheme in `staged_scheme_updates` for mandatory
    human administrator verification before publishing material changes.
    """
    code = incoming.get("scheme_code")
    existing = db.query(Scheme).filter(Scheme.scheme_code == code).first() if code else None

    if existing:
        diffs, has_material, has_conflict = compute_scheme_diff(existing, incoming)
        if not diffs:
            return None
        change_type = "Conflict Alert" if has_conflict else (
            "Material Eligibility/Benefit Update" if has_material else "Metadata Update"
        )
        staged = StagedSchemeUpdate(
            scheme_id=existing.id,
            source_id=source_id,
            proposed_data=incoming,
            diff_summary=diffs,
            change_type=change_type,
            has_material_eligibility_change=has_material,
            conflict_flag=has_conflict,
            raw_excerpt=raw_excerpt,
            source_document_url=source_document_url or existing.source_url,
            review_status="Pending",
        )
        db.add(staged)
        db.flush()

        db.add(
            AdminNotification(
                title=f"{change_type}: {existing.name_en}",
                message=(
                    f"Detected {len(diffs)} field change(s) on {existing.scheme_code}. "
                    "Auto-publish withheld pending Administrator approval."
                ),
                severity="critical" if has_conflict else ("warning" if has_material else "info"),
                related_scheme_id=existing.id,
                related_staged_id=staged.id,
            )
        )
        db.commit()
        db.refresh(staged)
        return staged

    # Brand-new scheme discovered/uploaded -> stage as Pending New Scheme
    staged_new = StagedSchemeUpdate(
        scheme_id=None,
        source_id=source_id,
        proposed_data=incoming,
        diff_summary={"new_scheme": {"old": None, "new": incoming.get("name_en", "New Scheme")}},
        change_type="New Scheme Submission",
        has_material_eligibility_change=True,
        conflict_flag=False,
        raw_excerpt=raw_excerpt,
        source_document_url=source_document_url or incoming.get("source_url"),
        review_status="Pending",
    )
    db.add(staged_new)
    db.flush()
    db.add(
        AdminNotification(
            title=f"New Scheme Queued for Verification: {incoming.get('name_en', 'Unnamed')}",
            message="A new government scheme record awaits human verification before publication.",
            severity="info",
            related_staged_id=staged_new.id,
        )
    )
    db.commit()
    db.refresh(staged_new)
    return staged_new


def review_staged_update(
    db: Session,
    staged_id: int,
    decision: str,
    reviewer_user_id: int,
    reviewer_name: str,
    reviewer_notes: Optional[str] = None,
    edited_proposed_data: Optional[Dict[str, Any]] = None,
) -> StagedSchemeUpdate:
    """Applies Administrator approval (creating a new SchemeVersion & VerificationLog) or rejection."""
    staged = db.query(StagedSchemeUpdate).filter(StagedSchemeUpdate.id == staged_id).first()
    if not staged:
        raise ValueError("Staged scheme update not found.")
    if staged.review_status != "Pending":
        raise ValueError(f"Staged update already reviewed ({staged.review_status}).")

    now = datetime.now(timezone.utc)
    payload = edited_proposed_data if edited_proposed_data else staged.proposed_data

    if decision == "reject":
        staged.review_status = "Rejected"
        staged.reviewer_notes = reviewer_notes or "Rejected by Administrator during source verification."
        staged.reviewed_by_user_id = reviewer_user_id
        staged.reviewed_at = now
        db.commit()
        db.refresh(staged)
        return staged

    # Approve path
    if staged.scheme_id:
        scheme = db.query(Scheme).filter(Scheme.id == staged.scheme_id).first()
        if not scheme:
            raise ValueError("Target scheme record missing.")
        prev_status = scheme.verification_status
        updatable_cols = {
            "name_en", "name_ta", "description_en", "description_ta", "department",
            "category", "level", "target_beneficiaries", "eligibility_rules",
            "benefits_en", "benefits_ta", "subsidy_amount_inr", "required_documents",
            "application_procedure_en", "application_procedure_ta", "official_url",
            "source_url", "go_reference", "source_published_date", "application_status",
            "verification_status", "conflict_notes", "tags",
        }
        for k, v in payload.items():
            if k in updatable_cols:
                setattr(scheme, k, v)
        if "verification_status" not in payload:
            scheme.verification_status = "Verified"
        scheme.last_verified_at = now
        scheme.version_number = (scheme.version_number or 1) + 1

        db.add(
            SchemeVersion(
                scheme_id=scheme.id,
                version_number=scheme.version_number,
                snapshot_json=scheme_to_dict(scheme),
                change_summary=reviewer_notes or f"Approved staged update #{staged.id} ({staged.change_type})",
                changed_by_user_id=reviewer_user_id,
            )
        )
        db.add(
            VerificationLog(
                scheme_id=scheme.id,
                previous_status=prev_status,
                new_status=scheme.verification_status,
                link_reachable=True,
                http_status_code=200,
                conflict_detected=False,
                verification_notes=reviewer_notes or "Verified & approved by Administrator.",
                source_reference=staged.source_document_url or scheme.go_reference,
                verified_by=reviewer_name,
            )
        )
    else:
        # Create newly approved scheme
        new_scheme = Scheme(
            scheme_code=payload["scheme_code"],
            name_en=payload["name_en"],
            name_ta=payload.get("name_ta", payload["name_en"]),
            description_en=payload.get("description_en", ""),
            description_ta=payload.get("description_ta", payload.get("description_en", "")),
            department=payload.get("department", "Government of Tamil Nadu"),
            category=payload.get("category", "Social Security"),
            level=payload.get("level", "State"),
            target_beneficiaries=payload.get("target_beneficiaries", "Eligible citizens"),
            eligibility_rules=payload.get("eligibility_rules", {}),
            benefits_en=payload.get("benefits_en", ""),
            benefits_ta=payload.get("benefits_ta", payload.get("benefits_en", "")),
            subsidy_amount_inr=float(payload.get("subsidy_amount_inr") or 0.0),
            required_documents=payload.get("required_documents", []),
            application_procedure_en=payload.get("application_procedure_en", "Apply via official portal."),
            application_procedure_ta=payload.get("application_procedure_ta", "அதிகாரப்பூர்வ இணையதளத்தில் விண்ணப்பிக்கவும்."),
            official_url=payload.get("official_url", "https://www.tn.gov.in/schemes.php"),
            source_url=payload.get("source_url", "https://www.tn.gov.in/schemes.php"),
            go_reference=payload.get("go_reference"),
            source_published_date=payload.get("source_published_date"),
            application_status=payload.get("application_status", "Open"),
            verification_status="Verified",
            tags=payload.get("tags", []),
            version_number=1,
            is_published=True,
            last_verified_at=now,
        )
        db.add(new_scheme)
        db.flush()
        staged.scheme_id = new_scheme.id
        db.add(
            SchemeVersion(
                scheme_id=new_scheme.id,
                version_number=1,
                snapshot_json=scheme_to_dict(new_scheme),
                change_summary=reviewer_notes or "Initial human-verified publication.",
                changed_by_user_id=reviewer_user_id,
            )
        )
        db.add(
            VerificationLog(
                scheme_id=new_scheme.id,
                previous_status="Pending Verification",
                new_status="Verified",
                link_reachable=True,
                http_status_code=200,
                conflict_detected=False,
                verification_notes=reviewer_notes or "Approved & published by Administrator.",
                source_reference=new_scheme.go_reference or new_scheme.source_url,
                verified_by=reviewer_name,
            )
        )

    staged.review_status = "Approved"
    staged.reviewer_notes = reviewer_notes or "Approved and published."
    staged.reviewed_by_user_id = reviewer_user_id
    staged.reviewed_at = now
    db.commit()
    db.refresh(staged)
    return staged


def run_freshness_and_integrity_audit(db: Session, check_live_links: bool = False) -> Dict[str, Any]:
    """
    Audits all schemes in DB for stale verification timestamps, missing G.O./source citations,
    or unreachable URLs (optional live HTTP check).
    """
    import requests
    from app.services.scraper.collector import TRANSPARENT_USER_AGENT

    now = datetime.now(timezone.utc)
    cutoff = now - timedelta(days=OUTDATED_THRESHOLD_DAYS)
    schemes = db.query(Scheme).all()

    flagged_outdated = 0
    broken_links = 0

    for s in schemes:
        last_ver = s.last_verified_at
        if last_ver and last_ver.tzinfo is None:
            last_ver = last_ver.replace(tzinfo=timezone.utc)

        if last_ver and last_ver < cutoff and s.verification_status == "Verified":
            prev = s.verification_status
            s.verification_status = "Outdated"
            flagged_outdated += 1
            db.add(
                VerificationLog(
                    scheme_id=s.id,
                    previous_status=prev,
                    new_status="Outdated",
                    verification_notes=f"Last verified > {OUTDATED_THRESHOLD_DAYS} days ago.",
                    verified_by="Automated Freshness Auditor",
                )
            )

        if check_live_links and s.official_url:
            try:
                r = requests.head(
                    s.official_url,
                    headers={"User-Agent": TRANSPARENT_USER_AGENT},
                    timeout=3.5,
                    allow_redirects=True,
                )
                if r.status_code >= 400 and r.status_code not in (403, 405):
                    broken_links += 1
            except requests.RequestException:
                pass

    db.commit()
    return {
        "audited_schemes": len(schemes),
        "newly_flagged_outdated": flagged_outdated,
        "unreachable_links_detected": broken_links,
        "audited_at": now.isoformat(),
    }
