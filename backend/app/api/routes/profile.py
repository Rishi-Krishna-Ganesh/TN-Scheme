"""Citizen socio-economic profile, 38-district Tamil Nadu geography, and household member endpoints."""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.models import CitizenProfile, FamilyMember, User
from app.schemas.schemas import (
    CitizenProfilePayload,
    CitizenProfileResponse,
    FamilyMemberSchema,
)
from app.services.seed_service import load_json_data

router = APIRouter(prefix="/profile", tags=["Citizen Profile & Geography"])


def _ensure_profile(db: Session, user: User) -> CitizenProfile:
    prof = db.query(CitizenProfile).filter(CitizenProfile.user_id == user.id).first()
    if not prof:
        prof = CitizenProfile(user_id=user.id, district="Chennai", residence_type="Rural")
        db.add(prof)
        db.commit()
        db.refresh(prof)
    return prof


@router.get("/geography")
def get_tn_geography():
    """Returns all 38 Tamil Nadu districts with Tamil names, regions, taluks, blocks, and sample villages."""
    districts = load_json_data("tn_districts.json")
    return {
        "state": "Tamil Nadu",
        "state_ta": "தமிழ்நாடு",
        "total_districts": len(districts),
        "districts": districts,
    }


@router.get("/sample-profiles")
def list_sample_profiles():
    """Returns pre-built rural & urban Tamil Nadu citizen/family personas for rapid demonstration."""
    return load_json_data("sample_profiles.json")


@router.get("/me", response_model=CitizenProfileResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return _ensure_profile(db, current_user)


@router.put("/me", response_model=CitizenProfileResponse)
def update_my_profile(
    payload: CitizenProfilePayload,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prof = _ensure_profile(db, current_user)
    for field, value in payload.model_dump().items():
        setattr(prof, field, value)
    db.commit()
    db.refresh(prof)
    return prof


@router.post("/family-members", response_model=FamilyMemberSchema, status_code=status.HTTP_201_CREATED)
def add_family_member(
    member_in: FamilyMemberSchema,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prof = _ensure_profile(db, current_user)
    data = member_in.model_dump(exclude={"id"})
    fm = FamilyMember(profile_id=prof.id, **data)
    db.add(fm)
    # Keep family_size at least count + 1
    prof.family_size = max(prof.family_size or 1, len(prof.family_members) + 2)
    db.commit()
    db.refresh(fm)
    return fm


@router.delete("/family-members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_family_member(
    member_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    prof = _ensure_profile(db, current_user)
    fm = (
        db.query(FamilyMember)
        .filter(FamilyMember.id == member_id, FamilyMember.profile_id == prof.id)
        .first()
    )
    if not fm:
        raise HTTPException(status_code=404, detail="Family member not found.")
    db.delete(fm)
    db.commit()
    return None


@router.post("/apply-sample/{profile_key}", response_model=CitizenProfileResponse)
def apply_sample_profile(
    profile_key: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    samples = load_json_data("sample_profiles.json")
    matched = next((s for s in samples if s["profile_key"] == profile_key), None)
    if not matched:
        raise HTTPException(status_code=404, detail="Sample profile key not found.")

    prof = _ensure_profile(db, current_user)
    for k, v in matched["profile"].items():
        if hasattr(prof, k):
            setattr(prof, k, v)

    db.query(FamilyMember).filter(FamilyMember.profile_id == prof.id).delete()
    for fm_data in matched.get("family_members", []):
        db.add(FamilyMember(profile_id=prof.id, **fm_data))

    db.commit()
    db.refresh(prof)
    return prof
