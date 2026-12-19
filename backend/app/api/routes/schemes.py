"""Government Scheme search, filtering, bilingual detail view, bookmarks, and recent views."""
from datetime import datetime, timezone
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.core.database import get_db
from app.models.models import SavedScheme, Scheme, User, VerificationLog, ViewedScheme
from app.services.ai.checklist_service import generate_scheme_document_checklist
from app.services.ai.rule_engine import evaluate_scheme_eligibility
from app.services.verification.verifier import scheme_to_dict

router = APIRouter(prefix="/schemes", tags=["Government Schemes"])


@router.get("")
def list_and_search_schemes(
    q: Optional[str] = Query(default=None, description="Search in English or Tamil"),
    category: Optional[str] = None,
    level: Optional[str] = None,
    district: Optional[str] = None,
    residence_type: Optional[str] = None,
    verification_status: Optional[str] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Scheme).filter(Scheme.is_published.is_(True))
    if category:
        query = query.filter(Scheme.category == category)
    if level:
        query = query.filter(Scheme.level == level)
    if verification_status:
        query = query.filter(Scheme.verification_status == verification_status)
    else:
        query = query.filter(Scheme.verification_status != "Archived")

    if q and q.strip():
        like_term = f"%{q.strip()}%"
        query = query.filter(
            or_(
                Scheme.name_en.ilike(like_term),
                Scheme.name_ta.ilike(like_term),
                Scheme.description_en.ilike(like_term),
                Scheme.description_ta.ilike(like_term),
                Scheme.department.ilike(like_term),
                Scheme.category.ilike(like_term),
                Scheme.scheme_code.ilike(like_term),
            )
        )

    all_rows = query.order_by(Scheme.category.asc(), Scheme.id.asc()).all()
    filtered = []
    for s in all_rows:
        rules = s.eligibility_rules or {}
        if district:
            allowed_d = rules.get("allowed_districts")
            if allowed_d and district not in allowed_d:
                continue
        if residence_type:
            allowed_r = rules.get("allowed_residence")
            if allowed_r and residence_type not in allowed_r:
                continue
        filtered.append(scheme_to_dict(s))

    categories = sorted(
        {r[0] for r in db.query(Scheme.category).filter(Scheme.is_published.is_(True)).distinct().all()}
    )

    return {
        "total": len(filtered),
        "categories": categories,
        "schemes": filtered,
    }


@router.get("/user/saved-and-recent")
def get_saved_and_recent_schemes(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    saved_rows = (
        db.query(SavedScheme, Scheme)
        .join(Scheme, SavedScheme.scheme_id == Scheme.id)
        .filter(SavedScheme.user_id == current_user.id)
        .order_by(SavedScheme.saved_at.desc())
        .all()
    )
    viewed_rows = (
        db.query(ViewedScheme, Scheme)
        .join(Scheme, ViewedScheme.scheme_id == Scheme.id)
        .filter(ViewedScheme.user_id == current_user.id)
        .order_by(ViewedScheme.viewed_at.desc())
        .limit(15)
        .all()
    )

    seen_recent = set()
    recent_unique = []
    for v_row, s_obj in viewed_rows:
        if s_obj.id not in seen_recent:
            seen_recent.add(s_obj.id)
            item = scheme_to_dict(s_obj)
            item["viewed_at"] = v_row.viewed_at.isoformat()
            recent_unique.append(item)

    return {
        "saved_schemes": [
            {**scheme_to_dict(s_obj), "saved_at": sv.saved_at.isoformat()}
            for sv, s_obj in saved_rows
        ],
        "recently_viewed": recent_unique,
    }


@router.post("/{scheme_id}/save")
def toggle_save_scheme(
    scheme_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    existing = (
        db.query(SavedScheme)
        .filter(SavedScheme.user_id == current_user.id, SavedScheme.scheme_id == scheme_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False, "scheme_id": scheme_id}

    db.add(SavedScheme(user_id=current_user.id, scheme_id=scheme_id))
    db.commit()
    return {"saved": True, "scheme_id": scheme_id}


@router.get("/{scheme_id}")
def get_scheme_details(
    scheme_id: int,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    scheme = db.query(Scheme).filter(Scheme.id == scheme_id).first()
    if not scheme:
        raise HTTPException(status_code=404, detail="Scheme not found.")

    s_dict = scheme_to_dict(scheme)
    is_saved = False
    personal_evaluation = None
    profile_dict = None

    if current_user:
        db.add(
            ViewedScheme(
                user_id=current_user.id,
                scheme_id=scheme.id,
                viewed_at=datetime.now(timezone.utc),
            )
        )
        db.commit()
        is_saved = (
            db.query(SavedScheme)
            .filter(SavedScheme.user_id == current_user.id, SavedScheme.scheme_id == scheme.id)
            .first()
            is not None
        )
        if current_user.profile:
            p = current_user.profile
            profile_dict = {c.name: getattr(p, c.name) for c in p.__table__.columns}
            personal_evaluation = evaluate_scheme_eligibility(profile_dict, s_dict)

    logs = (
        db.query(VerificationLog)
        .filter(VerificationLog.scheme_id == scheme.id)
        .order_by(VerificationLog.verified_at.desc())
        .limit(10)
        .all()
    )

    return {
        "scheme": s_dict,
        "is_saved": is_saved,
        "personal_evaluation": personal_evaluation,
        "smart_document_checklist": generate_scheme_document_checklist(s_dict, profile_dict),
        "verification_history": [
            {
                "id": lg.id,
                "previous_status": lg.previous_status,
                "new_status": lg.new_status,
                "conflict_detected": lg.conflict_detected,
                "verification_notes": lg.verification_notes,
                "source_reference": lg.source_reference,
                "verified_by": lg.verified_by,
                "verified_at": lg.verified_at.isoformat() if lg.verified_at else None,
            }
            for lg in logs
        ],
    }
