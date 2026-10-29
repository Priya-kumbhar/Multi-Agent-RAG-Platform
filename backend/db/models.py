import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base

# fixed: removed junk imports (distutils.command.upload, email.policy, logging.NullHandler)
# fixed: new_uuid and utc_now now defined as proper helper functions
# fixed: Column(datetime(...)) → Column(DateTime(...))
# fixed: Column(String(ForeignKey)) → Column(String(36), ForeignKey(...))
# fixed: Column args mixed up on uploaded_by and created_at in Document

Base = declarative_base()


def _new_uuid() -> str:
    """Generate a new UUID string."""
    return str(uuid.uuid4())


def _utc_now() -> datetime:
    """Return the current UTC time."""
    return datetime.now(timezone.utc)


class Organization(Base):
    __tablename__ = "organizations"

    id = Column(String(36), primary_key=True, default=_new_uuid)
    name = Column(String(255), unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utc_now)


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=_new_uuid)
    org_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    role = Column(String(50), default="member", nullable=False)
    created_at = Column(DateTime(timezone=True), default=_utc_now)


class Document(Base):  # fixed: was 'Document' with extra space
    __tablename__ = "documents"

    id = Column(String(36), primary_key=True, default=_new_uuid)
    org_id = Column(String(36), ForeignKey("organizations.id"), nullable=False)
    title = Column(String(500), nullable=False)
    file_type = Column(String(50))
    source = Column(String(100))
    source_id = Column(String(255))
    uploaded_by = Column(String(36), ForeignKey("users.id"))  # fixed: was Column(String(ForeignKey))
    created_at = Column(DateTime(timezone=True), default=_utc_now)  # fixed: wrong DateTime args


class DocumentPermission(Base):  # fixed: was documentPermission (wrong casing)
    __tablename__ = "document_permissions"  # fixed: was "document_permission" (singular)

    id = Column(String(36), primary_key=True, default=_new_uuid)
    document_id = Column(String(36), ForeignKey("documents.id"), nullable=False)
    principal_type = Column(String(20), nullable=False)   # fixed: columns were swapped
    principal_id = Column(String(255), nullable=False)    # fixed: wrong max lengths
    permission = Column(String(20), default="read", nullable=False)


def create_all_tables() -> None:
    """Create all tables in PostgreSQL. Requires DB to be running."""
    # Import here to avoid circular import with connection.py
    from backend.db.connection import engine
    Base.metadata.create_all(bind=engine)
    print("Tables created ✅")
