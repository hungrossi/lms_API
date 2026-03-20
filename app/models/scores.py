from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, String
from sqlalchemy.sql import func
from app.db.base import Base


class RetentionScore(Base):
    __tablename__ = "retention_scores"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    topic_id = Column(Integer, ForeignKey("topics.id"))
    week_number = Column(Integer)
    retention_percentage = Column(Float)  # 0-100
    risk_level = Column(String)  # 'low', 'medium', 'high'
    computed_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class BloomConfig(Base):
    __tablename__ = "bloom_config"

    id = Column(Integer, primary_key=True, index=True)
    level = Column(String, unique=True)  # 'remember', 'understand', 'apply', etc.
    pass_threshold = Column(Float)  # Percentage threshold to pass
    weight = Column(Float)  # Question weight in assessments
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class BusinessRule(Base):
    __tablename__ = "business_rules"

    id = Column(Integer, primary_key=True, index=True)
    rule_name = Column(String, unique=True)
    rule_logic = Column(String)  # JSON or description
    is_enabled = Column(Integer, default=1)  # 1 or 0
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class SyncRegistry(Base):
    __tablename__ = "sync_registry"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String)  # 'sap', 'nifi', etc.
    entity_type = Column(String)  # 'users', 'courses', etc.
    last_sync_at = Column(DateTime(timezone=True), nullable=True)
    status = Column(String, default="pending")  # 'pending', 'in_progress', 'completed', 'failed'
    error_message = Column(String, nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class DocumentMetadata(Base):
    __tablename__ = "documents_metadata"

    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id"))
    filename = Column(String)
    file_type = Column(String)
    sync_status = Column(String)  # 'pending', 'synced', 'indexed'
    indexed_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
