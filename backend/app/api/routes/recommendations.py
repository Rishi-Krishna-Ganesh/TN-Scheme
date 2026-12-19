"""Hybrid AI/ML Recommendation, Family Welfare Intelligence, and Smart Document Checklist endpoints."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import CitizenProfile, RecommendationLog, SavedScheme, Scheme, User
from app.schemas.schemas import CitizenProfilePayload
from app.services.ai.checklist_service import generate_consolidated_checklist
from app.services.ai.family_intelligence import analyze_family_welfare
from app.services.ai.ml_recommender import recommender_singleton
from app.services.verification.verifier import scheme_to_dict

router = APIRouter(prefix="/recommendations", tags=["Hybrid AI Recommendations & XAI"])


def _profile_model_to_dict(prof: CitizenProfile) -> dict:
    return {col.name: getattr(prof, col.name) for col in prof.__table__.columns}


def _load_active_scheme_dicts(db: Session) -> list[dict]:
    rows = (
        db.query(Scheme)
        .filter(Scheme.is_published.is_(True), Scheme.verification_status != "Archived")
        .all()
    )
    return [scheme_to_dict(s) for s in rows]


@router.get("/me")
def get_my_recommendations(
    include_ineligible: bool = Query(default=False),
    category: Optional[str] = None,
    level: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prof = db.query(CitizenProfile).filter(CitizenProfile.user_id == current_user.id).first()
    if not prof:
        prof = CitizenProfile(user_id=current_user.id, district="Chennai", residence_type="Rural")
        db.add(prof)
        db.commit()
        db.refresh(prof)

    profile_dict = _profile_model_to_dict(prof)
    schemes = _load_active_scheme_dicts(db)
    saved_ids = {
        row[0]
        for row in db.query(SavedScheme.scheme_id).filter(SavedScheme.user_id == current_user.id).all()
    }

    output = recommender_singleton.recommend(
        profile=profile_dict,
        schemes=schemes,
        include_ineligible=include_ineligible,
        category_filter=category,
        level_filter=level,
    )

    for rec in output["recommendations"]:
        rec["is_saved"] = rec["scheme"]["id"] in saved_ids

    top_cat = (
        output["recommendations"][0]["scheme"]["category"]
        if output["recommendations"]
        else None
    )
    db.add(
        RecommendationLog(
            user_id=current_user.id,
            district=prof.district or "Chennai",
            residence_type=prof.residence_type or "Rural",
            eligible_count=output["summary"]["eligible"],
            potentially_eligible_count=output["summary"]["potentially_eligible"],
            requires_info_count=output["summary"]["requires_info"],
            top_category=top_cat,
        )
    )
    db.commit()
    return output


@router.post("/preview")
def preview_recommendations_without_login(
    payload: CitizenProfilePayload,
    include_ineligible: bool = Query(default=False),
    db: Session = Depends(get_db),
):
    """Allows quick guest/citizen eligibility checks without storing PII."""
    schemes = _load_active_scheme_dicts(db)
    return recommender_singleton.recommend(
        profile=payload.model_dump(),
        schemes=schemes,
        include_ineligible=include_ineligible,
    )


@router.get("/family-intelligence")
def get_family_welfare_report(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prof = db.query(CitizenProfile).filter(CitizenProfile.user_id == current_user.id).first()
    if not prof:
        prof = CitizenProfile(user_id=current_user.id, district="Chennai", residence_type="Rural")
        db.add(prof)
        db.commit()
        db.refresh(prof)

    p_dict = _profile_model_to_dict(prof)
    members = [
        {col.name: getattr(fm, col.name) for col in fm.__table__.columns}
        for fm in prof.family_members
    ]
    schemes = _load_active_scheme_dicts(db)
    return analyze_family_welfare(
        primary_name=current_user.full_name,
        primary_profile=p_dict,
        family_members=members,
        schemes=schemes,
    )


@router.get("/document-checklist")
def get_smart_document_checklist(
    scope: str = Query(default="eligible", pattern="^(eligible|saved)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prof = db.query(CitizenProfile).filter(CitizenProfile.user_id == current_user.id).first()
    p_dict = _profile_model_to_dict(prof) if prof else {}
    schemes = _load_active_scheme_dicts(db)

    if scope == "saved":
        saved_ids = {
            r[0]
            for r in db.query(SavedScheme.scheme_id).filter(SavedScheme.user_id == current_user.id).all()
        }
        target_schemes = [s for s in schemes if s["id"] in saved_ids]
    else:
        rec_out = recommender_singleton.recommend(p_dict, schemes, include_ineligible=False)
        target_schemes = [
            r["scheme"]
            for r in rec_out["recommendations"]
            if r["eligibility_status"] == "Eligible"
        ][:10]

    return generate_consolidated_checklist(target_schemes, p_dict)
