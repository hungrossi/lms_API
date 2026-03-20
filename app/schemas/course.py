from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class TopicBase(BaseModel):
    title: str
    description: Optional[str] = None
    content: Optional[str] = None
    difficulty_level: str


class TopicResponse(TopicBase):
    id: int
    chapter_id: int
    created_at: datetime

    class Config:
        from_attributes = True


class ChapterBase(BaseModel):
    title: str
    description: Optional[str] = None
    order: int


class ChapterResponse(ChapterBase):
    id: int
    course_id: int
    topics: Optional[List[TopicResponse]] = []

    class Config:
        from_attributes = True


class CourseBase(BaseModel):
    title: str
    description: Optional[str] = None


class CourseCreate(CourseBase):
    pass


class CourseResponse(CourseBase):
    id: int
    is_active: bool
    created_by: int
    created_at: datetime

    class Config:
        from_attributes = True


class CourseDetailResponse(CourseResponse):
    chapters: Optional[List[ChapterResponse]] = []


class UserCourseProgress(BaseModel):
    course_id: int
    course_title: str
    status: str
    score: Optional[float] = None
    completion_percentage: float


class DashboardResponse(BaseModel):
    total_courses: int
    completed_courses: int
    in_progress_courses: int
    average_score: float
    courses: List[UserCourseProgress]
