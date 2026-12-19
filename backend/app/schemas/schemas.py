"""Pydantic v2 request and response validation schemas with data-minimisation checks."""
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator
from app.core.security import contains_aadhaar_number


class UserRegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=8, max_length=128)
    full_name: str = Field(..., min_length=2, max_length=180)
    phone: Optional[str] = Field(default=None, max_length=20)
    preferred_language: str = Field(default="en", pattern="^(en|ta|hi)$")

    @field_validator("full_name", "phone")
    @classmethod
    def prevent_aadhaar_storage(cls, v: Optional[str]) -> Optional[str]:
        if contains_aadhaar_number(v):
            raise ValueError(
                "For your privacy, never enter a 12-digit Aadhaar number in this informational prototype."
            )
        return v


class UserLoginRequest(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    preferred_language: str
    has_phone_on_file: bool = False
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class FamilyMemberSchema(BaseModel):
    id: Optional[int] = None
    member_name: str = Field(..., min_length=1, max_length=150)
    relationship: str = Field(..., min_length=2, max_length=64)
    age: int = Field(..., ge=0, le=120)
    gender: str = Field(..., min_length=3, max_length=32)
    marital_status: Optional[str] = "Single"
    occupation: Optional[str] = "Unemployed"
    employment_status: Optional[str] = "Unemployed"
    education_level: Optional[str] = "Secondary (10th)"
    is_differently_abled: bool = False
    disability_percentage: int = Field(default=0, ge=0, le=100)
    is_farmer: bool = False
    is_pregnant_or_lactating: bool = False
    is_government_school_student: bool = False

    model_config = ConfigDict(from_attributes=True)


class CitizenProfilePayload(BaseModel):
    age: Optional[int] = Field(default=None, ge=0, le=120)
    gender: Optional[str] = None
    marital_status: Optional[str] = None
    annual_family_income: Optional[float] = Field(default=None, ge=0, le=100_000_000)
    social_category: Optional[str] = None
    is_minority: bool = False
    is_differently_abled: bool = False
    disability_percentage: int = Field(default=0, ge=0, le=100)

    district: str = Field(default="Chennai", min_length=2, max_length=100)
    taluk: Optional[str] = None
    block: Optional[str] = None
    village: Optional[str] = None
    residence_type: str = Field(default="Rural", pattern="^(Rural|Urban)$")

    occupation: Optional[str] = None
    employment_status: Optional[str] = None
    education_level: Optional[str] = None
    is_government_school_student: bool = False
    is_first_generation_graduate: bool = False

    family_size: int = Field(default=1, ge=1, le=30)
    ration_card_type: Optional[str] = None

    is_farmer: bool = False
    land_ownership: Optional[str] = None
    land_area_acres: float = Field(default=0.0, ge=0.0, le=2000.0)
    crop_type: Optional[str] = None
    has_livestock_or_fisheries: bool = False

    housing_status: Optional[str] = None
    is_pregnant_or_lactating: bool = False
    is_widow_or_destitute: bool = False
    has_girl_child: bool = False
    has_bank_account: bool = True
    interests_notes: Optional[str] = Field(default=None, max_length=1000)

    @field_validator("interests_notes", "village", "taluk", "block")
    @classmethod
    def check_no_aadhaar(cls, v: Optional[str]) -> Optional[str]:
        if contains_aadhaar_number(v):
            raise ValueError(
                "Do not enter Aadhaar numbers. This prototype strictly practises data minimisation."
            )
        return v


class CitizenProfileResponse(CitizenProfilePayload):
    id: int
    user_id: int
    family_members: List[FamilyMemberSchema] = []
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SchemeBaseSchema(BaseModel):
    scheme_code: str
    name_en: str
    name_ta: str
    description_en: str
    description_ta: str
    department: str
    category: str
    level: str
    target_beneficiaries: str
    eligibility_rules: Dict[str, Any] = {}
    benefits_en: str
    benefits_ta: str
    subsidy_amount_inr: float = 0.0
    required_documents: List[str] = []
    application_procedure_en: str
    application_procedure_ta: str
    official_url: str
    source_url: str
    go_reference: Optional[str] = None
    source_published_date: Optional[str] = None
    application_status: str = "Open"
    verification_status: str = "Verified"
    conflict_notes: Optional[str] = None
    tags: List[str] = []


class SchemeResponse(SchemeBaseSchema):
    id: int
    last_verified_at: datetime
    version_number: int
    is_published: bool

    model_config = ConfigDict(from_attributes=True)


class ChatQueryRequest(BaseModel):
    message: str = Field(..., min_length=2, max_length=800)
    language: str = Field(default="auto", pattern="^(auto|en|ta|hi)$")
    use_profile_context: bool = True

    @field_validator("message")
    @classmethod
    def guard_aadhaar_in_chat(cls, v: str) -> str:
        if contains_aadhaar_number(v):
            raise ValueError("Please do not share your 12-digit Aadhaar number in chat.")
        return v


class StagedDecisionRequest(BaseModel):
    decision: str = Field(..., pattern="^(approve|reject)$")
    reviewer_notes: Optional[str] = None
    edited_proposed_data: Optional[Dict[str, Any]] = None
