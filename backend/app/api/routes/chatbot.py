"""Multilingual (Tamil / English / Optional Hindi) Grounded RAG Chatbot endpoint."""
from typing import Optional
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_optional_user
from app.core.database import get_db
from app.models.models import Scheme, User
from app.schemas.schemas import ChatQueryRequest
from app.services.chatbot.rag_chatbot import chatbot_singleton
from app.services.verification.verifier import scheme_to_dict

router = APIRouter(prefix="/chatbot", tags=["Multilingual RAG Chatbot"])


@router.post("/ask")
def ask_scheme_chatbot(
    payload: ChatQueryRequest,
    current_user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
):
    rows = db.query(Scheme).filter(Scheme.is_published.is_(True)).all()
    schemes = [scheme_to_dict(s) for s in rows]

    profile_dict = None
    if payload.use_profile_context and current_user and current_user.profile:
        p = current_user.profile
        profile_dict = {c.name: getattr(p, c.name) for c in p.__table__.columns}

    return chatbot_singleton.answer(
        message=payload.message,
        schemes=schemes,
        requested_language=payload.language,
        citizen_profile=profile_dict,
    )
