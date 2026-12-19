"""
Administrator & Verifier Governance APIs:
- District-wise analytics, recommendation stats, verification KPIs & ML model metrics
- Scheme CRUD with version history & verification log audit trail
- Human-in-the-Loop Staged Update Diff Review (Approve / Edit / Reject)
- Government Source Monitor trigger & PDF / OCR / CSV / JSON Dataset ingestion
- User role management & admin notifications
"""
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_admin_or_verifier
from app.core.database import get_db
from app.models.models import (
    AdminNotification,
    CitizenProfile,
    GovernmentSource,
    RecommendationLog,
    Scheme,
    SchemeVersion,
    StagedSchemeUpdate,
    User,
    VerificationLog,
)
from app.schemas.schemas import SchemeBaseSchema, StagedDecisionRequest
from app.services.ai.ml_recommender import ARTIFACTS_DIR
from app.services.scheduler.monitor import execute_source_monitoring_cycle
from app.services.scraper.collector import (
    extract_text_from_pdf_bytes,
    extract_text_via_ocr_bytes,
    parse_structured_dataset_upload,
)
from app.services.verification.verifier import (
    review_staged_update,
    scheme_to_dict,
    stage_candidate_update,
)

router = APIRouter(prefix="/admin", tags=["Admin Governance & Verification"])


@router.get("/analytics")
def get_admin_analytics(
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    total_schemes = db.query(Scheme).count()
    total_users = db.query(User).filter(User.role == "citizen").count()
    pending_reviews = (
        db.query(StagedSchemeUpdate).filter(StagedSchemeUpdate.review_status == "Pending").count()
    )
    unread_alerts = (
        db.query(AdminNotification).filter(AdminNotification.is_read.is_(False)).count()
    )

    ver_counts = dict(
        db.query(Scheme.verification_status, func.count(Scheme.id))
        .group_by(Scheme.verification_status)
        .all()
    )
    cat_counts = [
        {"category": cat, "count": cnt}
        for cat, cnt in db.query(Scheme.category, func.count(Scheme.id))
        .group_by(Scheme.category)
        .order_by(func.count(Scheme.id).desc())
        .all()
    ]
    level_counts = [
        {"level": lvl, "count": cnt}
        for lvl, cnt in db.query(Scheme.level, func.count(Scheme.id))
        .group_by(Scheme.level)
        .all()
    ]

    district_stats = [
        {
            "district": dist,
            "evaluations": int(cnt),
            "avg_eligible": round(float(avg_el or 0), 1),
            "avg_potential": round(float(avg_pot or 0), 1),
        }
        for dist, cnt, avg_el, avg_pot in db.query(
            RecommendationLog.district,
            func.count(RecommendationLog.id),
            func.avg(RecommendationLog.eligible_count),
            func.avg(RecommendationLog.potentially_eligible_count),
        )
        .group_by(RecommendationLog.district)
        .order_by(func.count(RecommendationLog.id).desc())
        .all()
    ]

    residence_split = [
        {"residence_type": r_type, "count": int(cnt)}
        for r_type, cnt in db.query(
            CitizenProfile.residence_type, func.count(CitizenProfile.id)
        )
        .group_by(CitizenProfile.residence_type)
        .all()
    ]

    ml_metrics = {}
    metrics_file = ARTIFACTS_DIR / "evaluation_metrics.json"
    if metrics_file.exists():
        try:
            ml_metrics = json.loads(metrics_file.read_text(encoding="utf-8"))
        except Exception:
            ml_metrics = {}

    notifications = (
        db.query(AdminNotification)
        .order_by(AdminNotification.created_at.desc())
        .limit(15)
        .all()
    )

    return {
        "kpis": {
            "total_schemes": total_schemes,
            "verified_schemes": ver_counts.get("Verified", 0),
            "conflicting_or_outdated": ver_counts.get("Conflicting Information", 0)
            + ver_counts.get("Outdated", 0),
            "pending_staged_reviews": pending_reviews,
            "registered_citizens": total_users,
            "unread_notifications": unread_alerts,
        },
        "verification_breakdown": [
            {"status": k, "count": v} for k, v in ver_counts.items()
        ],
        "category_distribution": cat_counts,
        "level_distribution": level_counts,
        "district_analytics": district_stats,
        "residence_distribution": residence_split,
        "ml_evaluation": ml_metrics,
        "notifications": [
            {
                "id": n.id,
                "title": n.title,
                "message": n.message,
                "severity": n.severity,
                "is_read": n.is_read,
                "related_scheme_id": n.related_scheme_id,
                "related_staged_id": n.related_staged_id,
                "created_at": n.created_at.isoformat() if n.created_at else None,
            }
            for n in notifications
        ],
    }


@router.get("/schemes")
def admin_list_schemes(
    verification_status: Optional[str] = None,
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    q = db.query(Scheme)
    if verification_status:
        q = q.filter(Scheme.verification_status == verification_status)
    rows = q.order_by(Scheme.updated_at.desc(), Scheme.id.asc()).all()
    return [scheme_to_dict(s) for s in rows]


@router.post("/schemes")
def admin_create_scheme(
    payload: SchemeBaseSchema,
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    if db.query(Scheme).filter(Scheme.scheme_code == payload.scheme_code).first():
        raise HTTPException(status_code=400, detail="Scheme code already exists.")

    now = datetime.now(timezone.utc)
    scheme = Scheme(
        **payload.model_dump(),
        last_verified_at=now,
        version_number=1,
        is_published=True,
    )
    db.add(scheme)
    db.flush()

    db.add(
        SchemeVersion(
            scheme_id=scheme.id,
            version_number=1,
            snapshot_json=scheme_to_dict(scheme),
            change_summary=f"Created directly by Admin ({admin_user.full_name})",
            changed_by_user_id=admin_user.id,
        )
    )
    db.add(
        VerificationLog(
            scheme_id=scheme.id,
            previous_status=None,
            new_status=scheme.verification_status,
            verification_notes="Created & verified via Admin Portal.",
            source_reference=scheme.go_reference or scheme.source_url,
            verified_by=admin_user.full_name,
        )
    )
    db.commit()
    db.refresh(scheme)
    return scheme_to_dict(scheme)


@router.put("/schemes/{scheme_id}")
def admin_update_scheme(
    scheme_id: int,
    payload: SchemeBaseSchema,
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    prev_ver = scheme.verification_status
    for k, v in payload.model_dump().items():
        setattr(scheme, k, v)
    scheme.version_number = (scheme.version_number or 1) + 1
    scheme.last_verified_at = datetime.now(timezone.utc)

    db.add(
        SchemeVersion(
            scheme_id=scheme.id,
            version_number=scheme.version_number,
            snapshot_json=scheme_to_dict(scheme),
            change_summary=f"Edited & verified by {admin_user.full_name}",
            changed_by_user_id=admin_user.id,
        )
    )
    db.add(
        VerificationLog(
            scheme_id=scheme.id,
            previous_status=prev_ver,
            new_status=scheme.verification_status,
            verification_notes=f"Updated version v{scheme.version_number} by Administrator.",
            source_reference=scheme.go_reference or scheme.source_url,
            verified_by=admin_user.full_name,
        )
    )
    db.commit()
    db.refresh(scheme)
    return scheme_to_dict(scheme)


@router.get("/schemes/{scheme_id}/versions")
def admin_get_scheme_versions(
    scheme_id: int,
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    versions = (
        db.query(SchemeVersion)
        .filter(SchemeVersion.scheme_id == scheme_id)
        .order_by(SchemeVersion.version_number.desc())
        .all()
    )
    return [
        {
            "id": v.id,
            "version_number": v.version_number,
            "change_summary": v.change_summary,
            "approved_at": v.approved_at.isoformat() if v.approved_at else None,
            "snapshot": v.snapshot_json,
        }
        for v in versions
    ]


@router.get("/staged-updates")
def list_staged_updates(
    review_status: Optional[str] = None,
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    q = db.query(StagedSchemeUpdate)
    if review_status:
        q = q.filter(StagedSchemeUpdate.review_status == review_status)
    rows = q.order_by(StagedSchemeUpdate.detected_at.desc()).all()

    out = []
    for r in rows:
        curr_scheme = db.query(Scheme).filter(Scheme.id == r.scheme_id).first() if r.scheme_id else None
        out.append({
            "id": r.id,
            "scheme_id": r.scheme_id,
            "current_scheme": scheme_to_dict(curr_scheme) if curr_scheme else None,
            "proposed_data": r.proposed_data,
            "diff_summary": r.diff_summary,
            "change_type": r.change_type,
            "has_material_eligibility_change": r.has_material_eligibility_change,
            "conflict_flag": r.conflict_flag,
            "raw_excerpt": r.raw_excerpt,
            "source_document_url": r.source_document_url,
            "review_status": r.review_status,
            "reviewer_notes": r.reviewer_notes,
            "detected_at": r.detected_at.isoformat() if r.detected_at else None,
            "reviewed_at": r.reviewed_at.isoformat() if r.reviewed_at else None,
        })
    return out


@router.post("/staged-updates/{staged_id}/review")
def decide_staged_update(
    staged_id: int,
    payload: StagedDecisionRequest,
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    try:
        reviewed = review_staged_update(
            db=db,
            staged_id=staged_id,
            decision=payload.decision,
            reviewer_user_id=admin_user.id,
            reviewer_name=admin_user.full_name,
            reviewer_notes=payload.reviewer_notes,
            edited_proposed_data=payload.edited_proposed_data,
        )
        return {
            "id": reviewed.id,
            "review_status": reviewed.review_status,
            "reviewer_notes": reviewed.reviewer_notes,
            "reviewed_at": reviewed.reviewed_at.isoformat() if reviewed.reviewed_at else None,
        }
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/sources")
def list_government_sources(
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    rows = db.query(GovernmentSource).order_by(GovernmentSource.id.asc()).all()
    return [
        {
            "id": s.id,
            "name": s.name,
            "base_url": s.base_url,
            "department": s.department,
            "ingestion_method": s.ingestion_method,
            "robots_compliant": s.robots_compliant,
            "last_checked_at": s.last_checked_at.isoformat() if s.last_checked_at else None,
            "last_http_status": s.last_http_status,
            "health_status": s.health_status,
            "notes": s.notes,
        }
        for s in rows
    ]


@router.post("/sources/run-monitor")
def trigger_source_monitor_now(
    live_probe: bool = Query(default=True),
    admin_user: User = Depends(require_admin_or_verifier),
):
    """Triggers an immediate compliant source monitoring & freshness verification run."""
    return execute_source_monitoring_cycle(live_network_probe=live_probe)


@router.post("/upload-document")
async def upload_government_document_or_dataset(
    file: UploadFile = File(...),
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    """
    Ingests Administrator-uploaded official files:
    - .json / .csv -> Stages structured scheme records into human approval queue
    - .pdf -> Extracts G.O. references, Rupee subsidy amounts & raw guideline text
    - .png / .jpg / .jpeg -> Runs Tamil+English OCR parser (with graceful diagnostic fallback)
    """
    content = await file.read()
    fname = (file.filename or "upload").lower()

    if fname.endswith((".json", ".csv")):
        try:
            records = parse_structured_dataset_upload(fname, content)
        except Exception as exc:
            raise HTTPException(status_code=400, detail=f"Failed to parse dataset: {exc}")

        staged_ids = []
        for rec in records:
            st = stage_candidate_update(
                db=db,
                incoming=rec,
                source_document_url=f"Admin Upload: {file.filename}",
                raw_excerpt=f"Uploaded by {admin_user.full_name}",
            )
            if st:
                staged_ids.append(st.id)

        return {
            "mode": "STRUCTURED_DATASET",
            "records_parsed": len(records),
            "staged_for_review_count": len(staged_ids),
            "staged_ids": staged_ids,
            "message": "Dataset staged in Human Verification Queue (not auto-published).",
        }

    if fname.endswith(".pdf"):
        extracted = extract_text_from_pdf_bytes(content)
        return {
            "mode": "PDF_GO_EXTRACTION",
            "filename": file.filename,
            **extracted,
        }

    if fname.endswith((".png", ".jpg", ".jpeg", ".webp")):
        ocr_res = extract_text_via_ocr_bytes(content)
        return {
            "mode": "SCANNED_DOCUMENT_OCR",
            "filename": file.filename,
            **ocr_res,
        }

    raise HTTPException(
        status_code=400,
        detail="Unsupported file type. Upload .json, .csv, .pdf, or image (.png/.jpg) for OCR.",
    )


@router.get("/users")
def admin_list_users(
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    users = db.query(User).order_by(User.created_at.desc()).limit(100).all()
    return [
        {
            "id": u.id,
            "email": u.email,
            "full_name": u.full_name,
            "role": u.role,
            "preferred_language": u.preferred_language,
            "is_active": u.is_active,
            "district": u.profile.district if u.profile else None,
            "residence_type": u.profile.residence_type if u.profile else None,
            "created_at": u.created_at.isoformat() if u.created_at else None,
        }
        for u in users
    ]


@router.post("/notifications/{notif_id}/read")
def mark_notification_read(
    notif_id: int,
    admin_user: User = Depends(require_admin_or_verifier),
    db: Session = Depends(get_db),
):
    notif = db.query(AdminNotification).filter(AdminNotification.id == notif_id).first()
    if not notif:
        raise HTTPException(status_code=404, detail="Notification not found.")
    notif.is_read = True
    db.commit()
    return {"id": notif.id, "is_read": True}
