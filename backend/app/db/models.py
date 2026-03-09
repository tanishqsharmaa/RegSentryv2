"""
RegSentry — Database Models
All SQLAlchemy ORM models for multi-tenant regulatory change detection.
"""
import enum
from datetime import datetime, timezone, timedelta

from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DateTime, ForeignKey,
    Enum as SAEnum, Float, JSON, Table, UniqueConstraint
)
from sqlalchemy.orm import relationship

from app.db.database import Base


# ─── Enums ────────────────────────────────────────────────

class UserRole(str, enum.Enum):
    ADMIN = "admin"
    MEMBER = "member"


class PlanType(str, enum.Enum):
    TRIAL = "trial"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class ChangeClassification(str, enum.Enum):
    COSMETIC = "cosmetic"
    MATERIAL = "material"


class Severity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ChangeType(str, enum.Enum):
    ADDED = "added"
    REMOVED = "removed"
    MODIFIED = "modified"
    MOVED = "moved"
    UNCHANGED = "unchanged"


class NotificationStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


# ─── M2M: Recipients <-> Documents ──────────────────────

recipient_document = Table(
    "recipient_document",
    Base.metadata,
    Column("recipient_id", Integer, ForeignKey("recipients.id", ondelete="CASCADE"), primary_key=True),
    Column("document_id", Integer, ForeignKey("documents.id", ondelete="CASCADE"), primary_key=True),
)


# ─── Models ──────────────────────────────────────────────

class Tenant(Base):
    __tablename__ = "tenants"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    plan = Column(SAEnum(PlanType), default=PlanType.TRIAL, nullable=False)
    trial_expires_at = Column(DateTime(timezone=True), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    users = relationship("User", back_populates="tenant", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="tenant", cascade="all, delete-orphan")
    sources = relationship("Source", back_populates="tenant", cascade="all, delete-orphan")
    recipients = relationship("Recipient", back_populates="tenant", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="tenant", cascade="all, delete-orphan")


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False)
    email = Column(String(320), unique=True, nullable=False, index=True)
    password_hash = Column(String(128), nullable=False)
    full_name = Column(String(255), nullable=True)
    role = Column(SAEnum(UserRole), default=UserRole.ADMIN, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    tenant = relationship("Tenant", back_populates="users")
    audit_logs = relationship("AuditLog", back_populates="user")


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)
    doc_type = Column(String(10), nullable=False)  # pdf, docx
    source_url = Column(Text, nullable=True)  # If linked to a source
    is_archived = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    # Relationships
    tenant = relationship("Tenant", back_populates="documents")
    versions = relationship("DocumentVersion", back_populates="document", cascade="all, delete-orphan", order_by="DocumentVersion.version_num")
    changes = relationship("Change", back_populates="document", cascade="all, delete-orphan")
    recipients = relationship("Recipient", secondary=recipient_document, back_populates="documents")


class DocumentVersion(Base):
    __tablename__ = "document_versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    version_num = Column(Integer, nullable=False)
    file_name = Column(String(500), nullable=True)
    file_size = Column(Integer, nullable=True)  # bytes
    raw_text = Column(Text, nullable=True)
    clauses_json = Column(JSON, nullable=True)  # [{id, text, section, ...}]
    page_count = Column(Integer, nullable=True)
    uploaded_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        UniqueConstraint("document_id", "version_num", name="uq_doc_version"),
    )

    # Relationships
    document = relationship("Document", back_populates="versions")


class Change(Base):
    __tablename__ = "changes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False, index=True)
    from_version_id = Column(Integer, ForeignKey("document_versions.id"), nullable=False)
    to_version_id = Column(Integer, ForeignKey("document_versions.id"), nullable=False)
    classification = Column(SAEnum(ChangeClassification), nullable=False)
    severity = Column(SAEnum(Severity), nullable=False)
    summary = Column(Text, nullable=True)  # LLM-generated summary
    total_clauses_changed = Column(Integer, default=0)
    material_changes_count = Column(Integer, default=0)
    cosmetic_changes_count = Column(Integer, default=0)
    detected_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    reviewed = Column(Boolean, default=False)
    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    document = relationship("Document", back_populates="changes")
    from_version = relationship("DocumentVersion", foreign_keys=[from_version_id])
    to_version = relationship("DocumentVersion", foreign_keys=[to_version_id])
    details = relationship("ChangeDetail", back_populates="change", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="change", cascade="all, delete-orphan")


class ChangeDetail(Base):
    __tablename__ = "change_details"

    id = Column(Integer, primary_key=True, autoincrement=True)
    change_id = Column(Integer, ForeignKey("changes.id", ondelete="CASCADE"), nullable=False, index=True)
    clause_ref = Column(String(100), nullable=True)  # e.g., "§1.2(a)"
    old_text = Column(Text, nullable=True)
    new_text = Column(Text, nullable=True)
    change_type = Column(SAEnum(ChangeType), nullable=False)
    classification = Column(SAEnum(ChangeClassification), nullable=False)
    severity = Column(SAEnum(Severity), nullable=False)
    explanation = Column(Text, nullable=True)  # Why this is material/cosmetic
    similarity_score = Column(Float, nullable=True)  # 0-1 semantic similarity

    # Relationships
    change = relationship("Change", back_populates="details")


class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(500), nullable=False)
    url = Column(Text, nullable=False)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=True)  # Linked document
    poll_interval_hours = Column(Integer, default=24)
    is_active = Column(Boolean, default=True, nullable=False)
    last_checked_at = Column(DateTime(timezone=True), nullable=True)
    last_hash = Column(String(64), nullable=True)  # SHA-256 of last downloaded content
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    tenant = relationship("Tenant", back_populates="sources")
    document = relationship("Document")


class Recipient(Base):
    __tablename__ = "recipients"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    email = Column(String(320), nullable=False)
    name = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    tenant = relationship("Tenant", back_populates="recipients")
    documents = relationship("Document", secondary=recipient_document, back_populates="recipients")
    notifications = relationship("Notification", back_populates="recipient")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)  # e.g., "document.upload", "recipient.add"
    entity_type = Column(String(50), nullable=True)  # e.g., "document", "source"
    entity_id = Column(Integer, nullable=True)
    details = Column(JSON, nullable=True)  # Extra context
    ip_address = Column(String(45), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # Relationships
    tenant = relationship("Tenant", back_populates="audit_logs")
    user = relationship("User", back_populates="audit_logs")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, autoincrement=True)
    change_id = Column(Integer, ForeignKey("changes.id", ondelete="CASCADE"), nullable=False, index=True)
    recipient_id = Column(Integer, ForeignKey("recipients.id", ondelete="CASCADE"), nullable=False)
    sent_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(SAEnum(NotificationStatus), default=NotificationStatus.PENDING, nullable=False)
    error_message = Column(Text, nullable=True)

    # Relationships
    change = relationship("Change", back_populates="notifications")
    recipient = relationship("Recipient", back_populates="notifications")
