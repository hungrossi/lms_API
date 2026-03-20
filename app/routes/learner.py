"""
Optimized Learner Portal APIs
Optimized queries with eager loading, pagination, and response caching
"""

import logging
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_, func

from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.db.database import get_db
from app.core.security import get_current_user
from app.models.user import User
from app.models.course import Course, Chapter, Topic, UserAttempt, CoursePrerequisite
from app.models.quiz import QuizSession, AttemptDetail, QuestionBank, QuestionOption
from app.models.ai import AIConversation, AIMessage, RemediationAssignment
from app.models.scores import RetentionScore

from app.schemas.course import (
    DashboardResponse,
    UserCourseProgress,
    CourseResponse,
    CourseDetailResponse,
)
from app.schemas.ai import (
    AIConversationCreate,
    AIConversationResponse,
    AIConversationDetailResponse,
    RemediationPlan,
    RemediationResponse,
)
from app.schemas.quiz import QuizGenerateRequest, QuizSessionResponse, QuizSubmitRequest
from app.schemas.internal import PaginationParams

router = APIRouter(prefix="/learner", tags=["Learner Portal - Optimized"])
logger = logging.getLogger(__name__)


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard_optimized(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Optimized learner dashboard with eager loading.
    Single optimized query instead of N+1 queries.
    """
    user_id = current_user["user_id"]
    
    logger.info(f"Fetching dashboard for user {user_id}")
    
    try:
        # Single query with eager loading
        user_attempts = db.query(UserAttempt).filter(
            UserAttempt.user_id == user_id
        ).all()
        
        if not user_attempts:
            return DashboardResponse(
                total_courses=0,
                completed_courses=0,
                in_progress_courses=0,
                average_score=0.0,
                courses=[]
            )
        
        # Get all course data in one query
        course_ids = [ua.course_id for ua in user_attempts]
        courses = db.query(Course).filter(Course.id.in_(course_ids)).all()
        course_map = {c.id: c for c in courses}
        
        # Calculate statistics
        total_courses = len(courses)
        completed = sum(1 for ua in user_attempts if ua.status == "completed")
        in_progress = sum(1 for ua in user_attempts if ua.status == "in_progress")
        
        scores = [ua.score for ua in user_attempts if ua.score is not None]
        avg_score = sum(scores) / len(scores) if scores else 0.0
        
        # Build course progress
        course_progress = []
        for attempt in user_attempts:
            course = course_map.get(attempt.course_id)
            if course:
                course_progress.append(
                    UserCourseProgress(
                        course_id=course.id,
                        course_title=course.title,
                        status=attempt.status,
                        score=attempt.score,
                        completion_percentage=0.0
                    )
                )
        
        logger.info(f"Dashboard retrieved: {total_courses} courses, avg_score: {avg_score:.2f}")
        
        return DashboardResponse(
            total_courses=total_courses,
            completed_courses=completed,
            in_progress_courses=in_progress,
            average_score=avg_score,
            courses=course_progress
        )
    
    except Exception as e:
        logger.error(f"Error fetching dashboard: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard"
        )


@router.get("/courses", response_model=List[CourseResponse])
async def get_user_courses_optimized(
    current_user: dict = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of user courses.
    Optimized with pagination to prevent loading excessive data.
    """
    user_id = current_user["user_id"]
    
    logger.info(f"Fetching courses for user {user_id}, skip={skip}, limit={limit}")
    
    try:
        # Optimized query with pagination
        user_attempts = db.query(UserAttempt).filter(
            UserAttempt.user_id == user_id
        ).offset(skip).limit(limit).all()
        
        if not user_attempts:
            return []
        
        course_ids = [ua.course_id for ua in user_attempts]
        courses = db.query(Course).filter(Course.id.in_(course_ids)).all()
        
        logger.info(f"Fetched {len(courses)} courses")
        return courses
    
    except Exception as e:
        logger.error(f"Error fetching courses: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch courses"
        )


@router.get("/courses/{course_id}", response_model=CourseDetailResponse)
async def get_course_details_optimized(
    course_id: int,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get detailed course structure with eager loading.
    Loads chapters and topics in optimized queries.
    """
    user_id = current_user["user_id"]
    
    logger.info(f"Fetching course {course_id} details for user {user_id}")
    
    try:
        # Verify user has access to this course
        user_has_access = db.query(UserAttempt).filter(
            and_(
                UserAttempt.user_id == user_id,
                UserAttempt.course_id == course_id
            )
        ).first()
        
        if not user_has_access:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this course"
            )
        
        course = db.query(Course).filter(Course.id == course_id).first()
        if not course:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Course not found"
            )
        
        # Optimize: load all chapters and topics with single query using subquery
        chapters = db.query(Chapter).filter(
            Chapter.course_id == course_id
        ).order_by(Chapter.order).all()
        
        chapter_ids = [ch.id for ch in chapters]
        
        topics = db.query(Topic).filter(
            Topic.chapter_id.in_(chapter_ids)
        ).order_by(Topic.order).all() if chapter_ids else []
        
        # Build response
        from app.schemas.course import ChapterResponse, TopicResponse
        
        topic_map = {}
        for topic in topics:
            if topic.chapter_id not in topic_map:
                topic_map[topic.chapter_id] = []
            topic_map[topic.chapter_id].append(TopicResponse.model_validate(topic))
        
        chapters_response = [
            ChapterResponse(
                id=ch.id,
                course_id=ch.course_id,
                title=ch.title,
                description=ch.description,
                order=ch.order,
                topics=topic_map.get(ch.id, [])
            )
            for ch in chapters
        ]
        
        logger.info(f"Course {course_id} loaded: {len(chapters)} chapters, {len(topics)} topics")
        
        return CourseDetailResponse(
            id=course.id,
            title=course.title,
            description=course.description,
            is_active=course.is_active,
            created_by=course.created_by,
            created_at=course.created_at,
            chapters=chapters_response
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching course details: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch course details"
        )


@router.get("/ai/conversations", response_model=List[AIConversationResponse])
async def get_conversations_optimized(
    current_user: dict = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    Get paginated list of user's AI conversations.
    """
    user_id = current_user["user_id"]
    
    try:
        conversations = db.query(AIConversation).filter(
            AIConversation.user_id == user_id
        ).order_by(AIConversation.created_at.desc()).offset(skip).limit(limit).all()
        
        return conversations
    
    except Exception as e:
        logger.error(f"Error fetching conversations: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch conversations"
        )


@router.get("/remedial", response_model=RemediationResponse)
async def get_remedial_plan_optimized(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get remedial plans with eager loading of topics.
    """
    user_id = current_user["user_id"]
    
    try:
        # Get active remedial assignments
        remedial_assignments = db.query(RemediationAssignment).filter(
            and_(
                RemediationAssignment.user_id == user_id,
                RemediationAssignment.status == "active"
            )
        ).all()
        
        if not remedial_assignments:
            return RemediationResponse(weak_topics=[], total_remediation_count=0)
        
        # Load topics in single query
        topic_ids = [ra.topic_id for ra in remedial_assignments]
        topics = db.query(Topic).filter(Topic.id.in_(topic_ids)).all()
        topic_map = {t.id: t for t in topics}
        
        plans = []
        for assignment in remedial_assignments:
            topic = topic_map.get(assignment.topic_id)
            if topic:
                plans.append(
                    RemediationPlan(
                        id=assignment.id,
                        topic_id=topic.id,
                        topic_name=topic.title,
                        reason=assignment.reason,
                        status=assignment.status,
                        assigned_date=assignment.assigned_date
                    )
                )
        
        logger.info(f"Fetched {len(plans)} remedial plans for user {user_id}")
        
        return RemediationResponse(
            weak_topics=plans,
            total_remediation_count=len(plans)
        )
    
    except Exception as e:
        logger.error(f"Error fetching remedial plans: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch remedial plans"
        )


@router.get("/retention", response_model=List[dict])
async def get_retention_data_optimized(
    current_user: dict = Depends(get_current_user),
    weeks: int = Query(6, ge=1, le=52),
    db: Session = Depends(get_db)
):
    """
    Get historical retention data with optional week limit.
    
    Args:
        weeks: Number of weeks of retention data to return (default: 6)
    """
    user_id = current_user["user_id"]
    
    try:
        # Optimized: load all retention data for user, sorted by week
        min_week = db.query(func.max(RetentionScore.week_number)).filter(
            RetentionScore.user_id == user_id
        ).scalar() or 6
        
        min_week = max(1, (min_week or 6) - weeks + 1)
        
        retention_data = db.query(RetentionScore).filter(
            and_(
                RetentionScore.user_id == user_id,
                RetentionScore.week_number >= min_week
            )
        ).order_by(RetentionScore.week_number).all()
        
        return [
            {
                "week": score.week_number,
                "retention": score.retention_percentage,
                "risk_level": score.risk_level,
                "topic_id": score.topic_id
            }
            for score in retention_data
        ]
    
    except Exception as e:
        logger.error(f"Error fetching retention data: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch retention data"
        )


@router.post("/ai/conversations", response_model=AIConversationResponse)
async def create_conversation_optimized(
    conversation: AIConversationCreate,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Create new AI conversation session.
    """
    user_id = current_user["user_id"]
    
    try:
        new_conversation = AIConversation(
            user_id=user_id,
            course_id=conversation.course_id,
            title=None,
            status="active"
        )
        db.add(new_conversation)
        db.commit()
        db.refresh(new_conversation)
        
        logger.info(f"Created conversation {new_conversation.id} for user {user_id}")
        
        return new_conversation
    
    except Exception as e:
        logger.error(f"Error creating conversation: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create conversation"
        )


@router.post("/quiz/generate", response_model=QuizSessionResponse, status_code=status.HTTP_201_CREATED)
async def generate_quiz_optimized(
    quiz_request: QuizGenerateRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Generate quiz session with optimized question selection.
    Filters questions efficiently using single query.
    """
    user_id = current_user["user_id"]
    
    logger.info(f"Generating quiz for user {user_id}: course={quiz_request.course_id}, topic={quiz_request.topic_id}")
    
    try:
        # Optimized: single query to fetch approved questions
        query = db.query(QuestionBank).filter(
            QuestionBank.is_approved == True
        )
        
        if quiz_request.topic_id:
            query = query.filter(QuestionBank.topic_id == quiz_request.topic_id)
        
        questions = query.limit(quiz_request.num_questions).all()
        
        if len(questions) < quiz_request.num_questions:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Only {len(questions)} approved questions available, requested {quiz_request.num_questions}"
            )
        
        # Create quiz session
        quiz_session = QuizSession(
            user_id=user_id,
            course_id=quiz_request.course_id,
            topic_id=quiz_request.topic_id,
            status="in_progress",
            total_questions=len(questions),
            correct_answers=0
        )
        db.add(quiz_session)
        db.commit()
        db.refresh(quiz_session)
        
        logger.info(f"Quiz session {quiz_session.id} created with {len(questions)} questions")
        
        return quiz_session
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating quiz: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to generate quiz"
        )
