"""
Enhanced schemas for Internal/Sync APIs with comprehensive validation.
"""

from pydantic import BaseModel, Field, validator
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta


class RetentionScoreBulkRequest(BaseModel):
    """Request for bulk retention score UPSERT."""
    
    records: List[Dict[str, Any]] = Field(..., min_items=1)
    source: str = Field(default="ai_engine", description="Source of retention score data")
    
    @validator('records')
    def validate_record_structure(cls, v):
        """Validate each record has required fields."""
        required_fields = {'user_id', 'topic_id', 'week_number', 'retention_percentage'}
        for i, record in enumerate(v):
            missing = required_fields - set(record.keys())
            if missing:
                raise ValueError(f"Record {i} missing fields: {missing}")
            
            # Validate data types and ranges
            if not isinstance(record.get('user_id'), int):
                raise ValueError(f"Record {i}: user_id must be integer")
            if not isinstance(record.get('topic_id'), int):
                raise ValueError(f"Record {i}: topic_id must be integer")
            if not isinstance(record.get('week_number'), int) or record['week_number'] < 1:
                raise ValueError(f"Record {i}: week_number must be positive integer")
            if not (0 <= record.get('retention_percentage', 0) <= 100):
                raise ValueError(f"Record {i}: retention_percentage must be 0-100")
        
        return v


class AttemptDetailBulkRequest(BaseModel):
    """Request for bulk attempt details INSERT."""
    
    records: List[Dict[str, Any]] = Field(..., min_items=1)
    quiz_session_id: int = Field(..., gt=0)
    source: str = Field(default="ai_engine")
    
    @validator('records')
    def validate_attempt_records(cls, v):
        """Validate attempt detail records."""
        required_fields = {'question_id', 'user_answer', 'is_correct', 'time_spent_seconds'}
        for i, record in enumerate(v):
            missing = required_fields - set(record.keys())
            if missing:
                raise ValueError(f"Record {i} missing fields: {missing}")
            
            if not isinstance(record.get('time_spent_seconds'), int) or record['time_spent_seconds'] < 0:
                raise ValueError(f"Record {i}: time_spent_seconds must be non-negative integer")
        
        return v


class SyncCompletionRequest(BaseModel):
    """Request for NiFi sync completion notification."""
    
    source: str = Field(..., description="Data source (e.g., 'sap')")
    entity_type: str = Field(..., description="Entity type synced (e.g., 'users', 'courses')")
    status: str = Field(default="completed", description="Sync status: completed, failed, partial")
    records_synced: int = Field(default=0, ge=0, description="Number of records synced")
    records_processed: int = Field(default=0, ge=0, description="Number of records processed")
    delta_token: Optional[str] = Field(None, description="Next sync delta token")
    error_message: Optional[str] = Field(None, description="Error details if status is failed")
    sync_start_time: Optional[datetime] = Field(None, description="Sync start timestamp")
    sync_end_time: Optional[datetime] = Field(None, description="Sync end timestamp")
    
    @validator('status')
    def validate_status(cls, v):
        """Validate sync status."""
        allowed = {'completed', 'failed', 'partial'}
        if v not in allowed:
            raise ValueError(f"Status must be one of {allowed}")
        return v
    
    @validator('error_message')
    def validate_error_message(cls, v, values):
        """Error message required if status is failed."""
        if values.get('status') == 'failed' and not v:
            raise ValueError("error_message required when status is 'failed'")
        return v


class AIQuestionGenerationRequest(BaseModel):
    """Request for AI-generated question insertion."""
    
    topic_id: int = Field(..., gt=0)
    questions: List[Dict[str, Any]] = Field(..., min_items=1)
    bloom_levels: Optional[List[str]] = None
    source: str = Field(default="ai_engine")
    
    @validator('questions')
    def validate_questions(cls, v):
        """Validate question structure."""
        required_fields = {'text', 'question_type', 'bloom_level', 'difficulty'}
        for i, q in enumerate(v):
            missing = required_fields - set(q.keys())
            if missing:
                raise ValueError(f"Question {i} missing fields: {missing}")
            
            if not isinstance(q.get('text'), str) or len(q['text'].strip()) < 5:
                raise ValueError(f"Question {i}: text must be at least 5 characters")
        
        return v


class RetentionScoreResponse(BaseModel):
    """Response from retention score operations."""
    
    success: bool
    message: str
    total_records: int
    inserted: int
    updated: int
    failed: int
    errors: List[str] = []
    processing_time_ms: float


class SyncCompletionResponse(BaseModel):
    """Response from sync completion."""
    
    success: bool
    message: str
    sync_registry_id: int
    records_synced: int
    next_delta_token: Optional[str]
    last_sync_at: datetime
    processing_time_ms: float


class AttemptDetailBulkResponse(BaseModel):
    """Response from bulk attempt detail insertion."""
    
    success: bool
    message: str
    total_records: int
    inserted: int
    failed: int
    errors: List[str] = []
    processing_time_ms: float
    affected_quiz_sessions: int


class PaginationParams(BaseModel):
    """Standard pagination parameters."""
    
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=50, ge=1, le=1000)
    sort_by: Optional[str] = None
    sort_order: str = Field(default="asc", pattern="^(asc|desc)$")
