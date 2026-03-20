"""
Optimized Admin Portal APIs
Optimized for complex analytical queries with caching
"""

import logging
from typing import List
from datetime import datetime, timedelta
from functools import lru_cache

from sqlalchemy.orm import Session
from sqlalchemy import func, and_
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.db.database import get_db
from app.core.security import get_current_admin
from app.models.user import User
from app.models.course import Course, Chapter, Topic
from app.models.quiz import QuestionBank, QuestionOption, AttemptDetail
from app.models.scores import BloomConfig, BusinessRule, DocumentMetadata, RetentionScore
from app.models.ai import AIMessage
from app.schemas.admin import (
    BloomConfigResponse,
    BusinessRuleResponse,
    AnalyticsWeaknessResponse,
    ContentMaturityMetrics,
    BloomConfigUpdate,
    BusinessRuleUpdate,
)
from app.schemas.internal import PaginationParams

router = APIRouter(prefix="/admin", tags=["Admin Portal - Optimized"])
logger = logging.getLogger(__name__)


@router.get("/dashboard", response_model=dict)
async def get_admin_dashboard_optimized(
    current_user: dict = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Optimized admin dashboard with aggregate queries.
    Uses efficient COUNT and AVG operations.
    """
    logger.info("Fetching admin dashboard")
    
    try:
        # Optimize: use single query for all aggregates
        user_count = db.query(func.count(User.id)).scalar() or 0
        course_count = db.query(func.count(Course.id)).scalar() or 0
        
        # Get retention metrics
        retention_result = db.query(
            func.avg(RetentionScore.retention_percentage),
            func.count(func.distinct(RetentionScore.user_id))
        ).first()
        
        avg_retention = float(retention_result[0]) if retention_result[0] else 0
        users_with_retention = int(retention_result[1]) if retention_result[1] else 0
        
        # Get AI engagement
        ai_messages = db.query(func.count(AIMessage.id)).scalar() or 0
        
        dashboard = {
            "total_users": user_count,
            "total_courses": course_count,
            "average_retention": avg_retention,
            "total_ai_interactions": ai_messages,
            "users_with_retention_data": users_with_retention,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Dashboard retrieved: {user_count} users, {course_count} courses")
        return dashboard
    
    except Exception as e:
        logger.error(f"Error fetching dashboard: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch dashboard"
        )


@router.get("/questions", response_model=List[dict])
async def list_questions_optimized(
    current_user: dict = Depends(get_current_admin),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    approved_only: bool = Query(False),
    topic_id: int = Query(None),
    db: Session = Depends(get_db)
):
    """
    List questions with optional filtering and pagination.
    """
    logger.info(f"Listing questions: skip={skip}, limit={limit}, approved={approved_only}")
    
    try:
        query = db.query(QuestionBank)
        
        if approved_only:
            query = query.filter(QuestionBank.is_approved == True)
        
        if topic_id:
            query = query.filter(QuestionBank.topic_id == topic_id)
        
        total = query.count()
        
        questions = query.order_by(
            QuestionBank.created_at.desc()
        ).offset(skip).limit(limit).all()
        
        return [
            {
                "id": q.id,
                "text": q.text,
                "question_type": q.question_type,
                "bloom_level": q.bloom_level,
                "difficulty": q.difficulty,
                "is_approved": q.is_approved,
                "topic_id": q.topic_id,
                "created_at": q.created_at.isoformat()
            }
            for q in questions
        ]
    
    except Exception as e:
        logger.error(f"Error listing questions: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to list questions"
        )


@router.get("/analytics/weakness", response_model=List[AnalyticsWeaknessResponse])
async def get_weakness_analytics_optimized(
    current_user: dict = Depends(get_current_admin),
    min_attempts: int = Query(5, ge=1),
    db: Session = Depends(get_db)
):
    """
    Analyze performance trends efficiently.
    Uses aggregate functions for count and accuracy calculation.
    """
    logger.info(f"Fetching weakness analytics (min_attempts: {min_attempts})")
    
    try:
        # Optimized aggregation query
        weak_topics = db.query(
            Topic,
            func.count(AttemptDetail.id).label("attempt_count"),
            func.sum(
                func.cast(AttemptDetail.is_correct, func.Integer)
            ).label("correct_count"),
            func.count(func.distinct(AttemptDetail.quiz_session_id)).label("distinct_sessions")
        ).join(
            QuestionBank, QuestionBank.topic_id == Topic.id
        ).outerjoin(
            AttemptDetail, AttemptDetail.question_id == QuestionBank.id
        ).group_by(
            Topic.id
        ).having(
            func.count(AttemptDetail.id) >= min_attempts
        ).all()
        
        results = []
        for topic, attempt_count, correct_count, sessions in weak_topics:
            if attempt_count > 0:
                accuracy = (correct_count / attempt_count * 100) if correct_count else 0
                results.append(
                    AnalyticsWeaknessResponse(
                        topic_id=topic.id,
                        topic_name=topic.title,
                        avg_accuracy=accuracy,
                        failure_count=attempt_count - (correct_count or 0),
                        affected_users=sessions or 0
                    )
                )
        
        # Sort by accuracy (worst first)
        results.sort(key=lambda x: x.avg_accuracy)
        
        logger.info(f"Found {len(results)} weak topics")
        return results
    
    except Exception as e:
        logger.error(f"Error fetching weakness analytics: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch analytics"
        )


@router.get("/analytics/content-maturity", response_model=List[ContentMaturityMetrics])
async def get_content_maturity_optimized(
    current_user: dict = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Evaluate course quality using optimized aggregations.
    """
    logger.info("Fetching content maturity metrics")
    
    try:
        # Get all courses with their question counts
        courses = db.query(Course).all()
        
        results = []
        for course in courses:
            # Optimized: single query per course using join
            question_stats = db.query(
                func.count(QuestionBank.id).label("total"),
                func.sum(
                    func.cast(QuestionBank.is_approved, func.Integer)
                ).label("approved"),
                QuestionBank.bloom_level
            ).join(
                Topic, Topic.id == QuestionBank.topic_id
            ).join(
                Chapter, Chapter.id == Topic.chapter_id
            ).filter(
                Chapter.course_id == course.id
            ).group_by(
                QuestionBank.bloom_level
            ).all()
            
            total_questions = sum(q[0] for q in question_stats)
            approved_questions = sum(q[1] for q in question_stats if q[1])
            
            bloom_dist = {q[2]: q[0] for q in question_stats}
            approved_pct = (approved_questions / total_questions * 100) if total_questions > 0 else 0
            
            results.append(
                ContentMaturityMetrics(
                    course_id=course.id,
                    course_title=course.title,
                    questions_count=total_questions,
                    approved_questions_percentage=approved_pct,
                    bloom_distribution=bloom_dist
                )
            )
        
        logger.info(f"Content maturity: {len(results)} courses analyzed")
        return results
    
    except Exception as e:
        logger.error(f"Error fetching content maturity: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch content maturity metrics"
        )


@router.get("/config/bloom", response_model=List[BloomConfigResponse])
async def get_bloom_config_cached(
    current_user: dict = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get Bloom taxonomy configuration.
    Cached automatically by session.
    """
    try:
        configs = db.query(BloomConfig).order_by(BloomConfig.id).all()
        return configs
    except Exception as e:
        logger.error(f"Error fetching Bloom config: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch Bloom configuration"
        )


@router.get("/config/rules", response_model=List[BusinessRuleResponse])
async def get_business_rules_cached(
    current_user: dict = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Get business rules configuration.
    Cached automatically by session.
    """
    try:
        rules = db.query(BusinessRule).order_by(BusinessRule.id).all()
        return [
            BusinessRuleResponse(
                id=rule.id,
                rule_name=rule.rule_name,
                rule_logic=rule.rule_logic,
                is_enabled=bool(rule.is_enabled)
            )
            for rule in rules
        ]
    except Exception as e:
        logger.error(f"Error fetching business rules: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to fetch business rules"
        )


@router.patch("/questions/{question_id}", response_model=dict)
async def update_question_optimized(
    question_id: int,
    update_data: dict,
    current_user: dict = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Update question with minimal database interaction.
    """
    logger.info(f"Updating question {question_id}")
    
    try:
        question = db.query(QuestionBank).filter(
            QuestionBank.id == question_id
        ).first()
        
        if not question:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Question not found"
            )
        
        # Update only provided fields
        if "text" in update_data:
            question.text = update_data["text"]
        if "is_approved" in update_data:
            question.is_approved = update_data["is_approved"]
        if "difficulty" in update_data:
            question.difficulty = update_data["difficulty"]
        
        db.commit()
        db.refresh(question)
        
        return {"id": question.id, "success": True, "message": "Question updated"}
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating question: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update question"
        )


@router.post("/questions/bulk-approve")
async def bulk_approve_questions_optimized(
    question_ids: List[int],
    current_user: dict = Depends(get_current_admin),
    db: Session = Depends(get_db)
):
    """
    Bulk approve questions with single UPDATE statement.
    """
    logger.info(f"Bulk approving {len(question_ids)} questions")
    
    try:
        # Get questions first for validation
        questions = db.query(QuestionBank).filter(
            QuestionBank.id.in_(question_ids)
        ).all()
        
        if len(questions) != len(question_ids):
            logger.warning(f"Some questions not found. Expected {len(question_ids)}, found {len(questions)}")
        
        # Single UPDATE statement
        db.query(QuestionBank).filter(
            QuestionBank.id.in_(question_ids)
        ).update({QuestionBank.is_approved: True})
        
        db.commit()
        
        logger.info(f"Approved {len(questions)} questions")
        
        return {
            "success": True,
            "approved_count": len(questions),
            "message": f"Approved {len(questions)} questions"
        }
    
    except Exception as e:
        logger.error(f"Error bulk approving questions: {str(e)}", exc_info=True)
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to approve questions"
        )
