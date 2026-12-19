"""SQLAlchemy 2.0 ORM Models aligned with PostgreSQL database/schema.sql."""
from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship as orm_relationship
from app.core.database import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone_encrypted = Column(Text, nullable=True)
    password_hash = Column(Text, nullable=False)
    full_name = Column(String(200), nullable=False)
    role = Column(String(32), nullable=False, default="citizen", index=True)  # citizen | verifier | admin
    preferred_language = Column(String(10), nullable=False, default="en")  # en | ta | hi
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    profile = orm_relationship("CitizenProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    saved_schemes = orm_relationship("SavedScheme", back_populates="user", cascade="all, delete-orphan")
    viewed_schemes = orm_relationship("ViewedScheme", back_populates="user", cascade="all, delete-orphan")


class CitizenProfile(Base):
    __tablename__ = "citizen_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)

    age = Column(Integer, nullable=True)
    gender = Column(String(32), nullable=True)  # Male | Female | Transgender | Other
    marital_status = Column(String(40), nullable=True)  # Single | Married | Widowed | Divorced | Deserted
    annual_family_income = Column(Float, nullable=True)
    social_category = Column(String(32), nullable=True)  # Voluntary: General | BC | BCM | MBC | DNC | SC | SCA | ST | Prefer Not to Say
    is_minority = Column(Boolean, default=False)
    is_differently_abled = Column(Boolean, default=False)
    disability_percentage = Column(Integer, default=0)

    district = Column(String(100), nullable=False, default="Chennai", index=True)
    taluk = Column(String(120), nullable=True)
    block = Column(String(120), nullable=True)
    village = Column(String(150), nullable=True)
    residence_type = Column(String(20), nullable=False, default="Rural", index=True)  # Rural | Urban

    occupation = Column(String(100), nullable=True, index=True)
    employment_status = Column(String(64), nullable=True)
    education_level = Column(String(80), nullable=True)
    is_government_school_student = Column(Boolean, default=False)
    is_first_generation_graduate = Column(Boolean, default=False)

    family_size = Column(Integer, default=1)
    ration_card_type = Column(String(32), nullable=True)  # PHH | AAY | NPHH | NPHH-S | NPHH-NC | None

    is_farmer = Column(Boolean, default=False)
    land_ownership = Column(String(40), nullable=True)  # Landowner | Small/Marginal Farmer | Tenant Farmer | Landless
    land_area_acres = Column(Float, default=0.0)
    crop_type = Column(String(120), nullable=True)
    has_livestock_or_fisheries = Column(Boolean, default=False)

    housing_status = Column(String(50), nullable=True)  # Kutcha/Hut | Tiled/Semi-Pucca | Own Pucca House | Rented | Homeless
    is_pregnant_or_lactating = Column(Boolean, default=False)
    is_widow_or_destitute = Column(Boolean, default=False)
    has_girl_child = Column(Boolean, default=False)
    has_bank_account = Column(Boolean, default=True)
    interests_notes = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    user = orm_relationship("User", back_populates="profile")
    family_members = orm_relationship("FamilyMember", back_populates="profile", cascade="all, delete-orphan")


class FamilyMember(Base):
    __tablename__ = "family_members"

    id = Column(Integer, primary_key=True, index=True)
    profile_id = Column(Integer, ForeignKey("citizen_profiles.id", ondelete="CASCADE"), nullable=False, index=True)
    member_name = Column(String(150), nullable=False)
    relationship = Column(String(64), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(32), nullable=False)
    marital_status = Column(String(40), default="Single")
    occupation = Column(String(100), default="Unemployed")
    employment_status = Column(String(64), default="Unemployed")
    education_level = Column(String(80), default="Secondary (10th)")
    is_differently_abled = Column(Boolean, default=False)
    disability_percentage = Column(Integer, default=0)
    is_farmer = Column(Boolean, default=False)
    is_pregnant_or_lactating = Column(Boolean, default=False)
    is_government_school_student = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    profile = orm_relationship("CitizenProfile", back_populates="family_members")


class Scheme(Base):
    __tablename__ = "schemes"

    id = Column(Integer, primary_key=True, index=True)
    scheme_code = Column(String(64), unique=True, nullable=False, index=True)
    name_en = Column(String(300), nullable=False)
    name_ta = Column(String(400), nullable=False)
    description_en = Column(Text, nullable=False)
    description_ta = Column(Text, nullable=False)
    department = Column(String(250), nullable=False)
    category = Column(String(100), nullable=False, index=True)
    level = Column(String(20), nullable=False, index=True)  # State | Central | Joint
    target_beneficiaries = Column(Text, nullable=False)
    eligibility_rules = Column(JSON, nullable=False, default=dict)
    benefits_en = Column(Text, nullable=False)
    benefits_ta = Column(Text, nullable=False)
    subsidy_amount_inr = Column(Float, default=0.0)
    required_documents = Column(JSON, nullable=False, default=list)
    application_procedure_en = Column(Text, nullable=False)
    application_procedure_ta = Column(Text, nullable=False)
    official_url = Column(Text, nullable=False)
    source_url = Column(Text, nullable=False)
    go_reference = Column(String(250), nullable=True)
    source_published_date = Column(String(32), nullable=True)
    last_verified_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    application_status = Column(String(40), nullable=False, default="Open")
    verification_status = Column(String(40), nullable=False, default="Verified", index=True)
    conflict_notes = Column(Text, nullable=True)
    version_number = Column(Integer, nullable=False, default=1)
    is_published = Column(Boolean, nullable=False, default=True)
    tags = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow)

    versions = orm_relationship("SchemeVersion", back_populates="scheme", cascade="all, delete-orphan")
    verification_logs = orm_relationship("VerificationLog", back_populates="scheme", cascade="all, delete-orphan")


class GovernmentSource(Base):
    __tablename__ = "government_sources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    base_url = Column(Text, unique=True, nullable=False)
    department = Column(String(250), nullable=False)
    ingestion_method = Column(String(120), nullable=False)
    robots_compliant = Column(Boolean, nullable=False, default=True)
    last_checked_at = Column(DateTime(timezone=True), nullable=True)
    last_http_status = Column(Integer, nullable=True)
    health_status = Column(String(40), nullable=False, default="Healthy")
    notes = Column(Text, nullable=True)


class SchemeVersion(Base):
    __tablename__ = "scheme_versions"

    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    version_number = Column(Integer, nullable=False)
    snapshot_json = Column(JSON, nullable=False)
    change_summary = Column(Text, nullable=False)
    changed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    scheme = orm_relationship("Scheme", back_populates="versions")


class VerificationLog(Base):
    __tablename__ = "verification_logs"

    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False, index=True)
    previous_status = Column(String(40), nullable=True)
    new_status = Column(String(40), nullable=False)
    link_reachable = Column(Boolean, default=True)
    http_status_code = Column(Integer, nullable=True)
    conflict_detected = Column(Boolean, default=False)
    verification_notes = Column(Text, nullable=True)
    source_reference = Column(Text, nullable=True)
    verified_by = Column(String(120), nullable=False)
    verified_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    scheme = orm_relationship("Scheme", back_populates="verification_logs")


class StagedSchemeUpdate(Base):
    __tablename__ = "staged_scheme_updates"

    id = Column(Integer, primary_key=True, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True)
    source_id = Column(Integer, ForeignKey("government_sources.id", ondelete="SET NULL"), nullable=True)
    proposed_data = Column(JSON, nullable=False)
    diff_summary = Column(JSON, nullable=False)
    change_type = Column(String(50), nullable=False)  # Eligibility Update | Benefit Revision | New Scheme | Conflict Alert
    has_material_eligibility_change = Column(Boolean, nullable=False, default=True)
    conflict_flag = Column(Boolean, nullable=False, default=False)
    raw_excerpt = Column(Text, nullable=True)
    source_document_url = Column(Text, nullable=True)
    review_status = Column(String(32), nullable=False, default="Pending")  # Pending | Approved | Rejected
    reviewer_notes = Column(Text, nullable=True)
    reviewed_by_user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    detected_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    reviewed_at = Column(DateTime(timezone=True), nullable=True)


class AdminNotification(Base):
    __tablename__ = "admin_notifications"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(250), nullable=False)
    message = Column(Text, nullable=False)
    severity = Column(String(20), nullable=False, default="info")  # info | warning | critical
    related_scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="SET NULL"), nullable=True)
    related_staged_id = Column(Integer, ForeignKey("staged_scheme_updates.id", ondelete="SET NULL"), nullable=True)
    is_read = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)


class SavedScheme(Base):
    __tablename__ = "saved_schemes"
    __table_args__ = (UniqueConstraint("user_id", "scheme_id", name="uq_user_saved_scheme"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False)
    saved_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    user = orm_relationship("User", back_populates="saved_schemes")


class ViewedScheme(Base):
    __tablename__ = "viewed_schemes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    scheme_id = Column(Integer, ForeignKey("schemes.id", ondelete="CASCADE"), nullable=False)
    viewed_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)

    user = orm_relationship("User", back_populates="viewed_schemes")


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    district = Column(String(100), nullable=False, index=True)
    residence_type = Column(String(20), nullable=False)
    eligible_count = Column(Integer, nullable=False, default=0)
    potentially_eligible_count = Column(Integer, nullable=False, default=0)
    requires_info_count = Column(Integer, nullable=False, default=0)
    top_category = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
