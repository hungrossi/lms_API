from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class AIMessageCreate(BaseModel):
    message: str
    sender: str  # 'user' or 'ai'


class AIMessageResponse(AIMessageCreate):
    id: int
    conversation_id: int
    tokens_used: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AIConversationCreate(BaseModel):
    course_id: Optional[int] = None


class AIConversationResponse(BaseModel):
    id: int
    user_id: int
    course_id: Optional[int] = None
    title: Optional[str] = None
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class AIConversationDetailResponse(AIConversationResponse):
    messages: Optional[List[AIMessageResponse]] = []


class RemediationPlan(BaseModel):
    id: int
    topic_id: int
    topic_name: str
    reason: str
    status: str
    assigned_date: datetime

    class Config:
        from_attributes = True


class RemediationResponse(BaseModel):
    weak_topics: List[RemediationPlan]
    total_remediation_count: int
