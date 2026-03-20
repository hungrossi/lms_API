from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class QuestionOptionCreate(BaseModel):
    text: str
    is_correct: bool
    order: int


class QuestionOptionResponse(QuestionOptionCreate):
    id: int
    question_id: int

    class Config:
        from_attributes = True


class QuestionBase(BaseModel):
    text: str
    question_type: str
    bloom_level: str
    difficulty: str
    topic_id: int


class QuestionCreateRequest(QuestionBase):
    options: List[QuestionOptionCreate]


class QuestionResponse(QuestionBase):
    id: int
    is_approved: bool
    created_by: int
    created_at: datetime
    options: Optional[List[QuestionOptionResponse]] = []

    class Config:
        from_attributes = True


class QuestionApprovalUpdate(BaseModel):
    is_approved: bool


class QuestionTextUpdate(BaseModel):
    text: Optional[str] = None
    question_type: Optional[str] = None
    difficulty: Optional[str] = None


class BulkQuestionApprovalRequest(BaseModel):
    question_ids: List[int]


class QuizGenerateRequest(BaseModel):
    course_id: int
    topic_id: Optional[int] = None
    num_questions: int = 10


class AttemptDetailResponse(BaseModel):
    id: int
    quiz_session_id: int
    question_id: int
    user_answer: Optional[str] = None
    is_correct: bool
    time_spent_seconds: int

    class Config:
        from_attributes = True


class QuizSessionResponse(BaseModel):
    id: int
    user_id: int
    course_id: int
    status: str
    score: Optional[float] = None
    total_questions: int
    correct_answers: int
    started_at: datetime
    submitted_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class QuizSubmitRequest(BaseModel):
    answers: List[dict]  # [{question_id: int, answer: str, time_spent: int}]


class QuizSummaryRequest(BaseModel):
    course_id: int
    chapter_id: Optional[int] = None
