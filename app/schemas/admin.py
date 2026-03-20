from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class RetentionScoreResponse(BaseModel):
    id: int
    user_id: int
    topic_id: int
    week_number: int
    retention_percentage: float
    risk_level: str

    class Config:
        from_attributes = True


class TeamMemberRisk(BaseModel):
    user_id: int
    username: str
    risk_level: str
    retention_score: float


class AnalyticsWeaknessResponse(BaseModel):
    topic_id: int
    topic_name: str
    avg_accuracy: float
    failure_count: int
    affected_users: int


class ContentMaturityMetrics(BaseModel):
    course_id: int
    course_title: str
    questions_count: int
    approved_questions_percentage: float
    bloom_distribution: dict  # bloom_level: count


class BloomConfigResponse(BaseModel):
    id: int
    level: str
    pass_threshold: float
    weight: float

    class Config:
        from_attributes = True


class BusinessRuleResponse(BaseModel):
    id: int
    rule_name: str
    rule_logic: str
    is_enabled: bool

    class Config:
        from_attributes = True


class BloomConfigUpdate(BaseModel):
    pass_threshold: float
    weight: Optional[float] = None


class BusinessRuleUpdate(BaseModel):
    rule_logic: Optional[str] = None
    is_enabled: Optional[bool] = None


class SyncStatusResponse(BaseModel):
    source: str
    entity_type: str
    last_sync_at: Optional[datetime] = None
    status: str
    error_message: Optional[str] = None
