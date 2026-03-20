"""
Enhanced database utilities for optimized queries and bulk operations.
Provides connection management, logging, and asyncpg integration.
"""

import logging
from typing import List, Dict, Any, Optional
from contextlib import asynccontextmanager
from sqlalchemy.orm import Session
from sqlalchemy import text, event, pool
from sqlalchemy.pool import NullPool

logger = logging.getLogger(__name__)


class BulkInsertManager:
    """Handles bulk insert operations for high-volume data ingestion."""
    
    MAX_BATCH_SIZE = 1000
    
    @staticmethod
    def chunk_list(data: List[Any], chunk_size: int = MAX_BATCH_SIZE) -> List[List[Any]]:
        """Split list into chunks for batch processing."""
        for i in range(0, len(data), chunk_size):
            yield data[i:i + chunk_size]
    
    @staticmethod
    def bulk_insert_with_logging(
        db: Session,
        model_class,
        data: List[Dict[str, Any]],
        batch_size: int = MAX_BATCH_SIZE
    ) -> Dict[str, int]:
        """
        Perform bulk insert with logging and transaction management.
        
        Args:
            db: Database session
            model_class: SQLAlchemy model class
            data: List of dictionaries to insert
            batch_size: Size of each batch
            
        Returns:
            Dictionary with success/failure counts and details
        """
        results = {
            "total_records": len(data),
            "inserted": 0,
            "failed": 0,
            "errors": []
        }
        
        logger.info(f"Starting bulk insert for {model_class.__name__}. Total records: {len(data)}")
        
        for batch in BulkInsertManager.chunk_list(data, batch_size):
            try:
                objects = [model_class(**item) for item in batch]
                db.add_all(objects)
                db.flush()
                results["inserted"] += len(batch)
                logger.debug(f"Inserted batch of {len(batch)} records into {model_class.__name__}")
            except Exception as e:
                results["failed"] += len(batch)
                error_msg = f"Batch failed: {str(e)}"
                results["errors"].append(error_msg)
                logger.error(f"Error during bulk insert: {error_msg}")
                db.rollback()
        
        try:
            db.commit()
            logger.info(f"Bulk insert completed: {results['inserted']} inserted, {results['failed']} failed")
        except Exception as e:
            logger.error(f"Commit failed after bulk insert: {str(e)}")
            results["failed"] += results["inserted"]
            results["inserted"] = 0
            db.rollback()
        
        return results


class OptimizedQueryBuilder:
    """Builds optimized queries with eager loading and proper joins."""
    
    @staticmethod
    def get_user_courses_with_progress(db: Session, user_id: int):
        """Get all user courses with progress in single query."""
        from app.models.course import Course, UserAttempt
        
        return db.query(
            Course,
            UserAttempt
        ).outerjoin(
            UserAttempt, (Course.id == UserAttempt.course_id) & (UserAttempt.user_id == user_id)
        ).filter(
            UserAttempt.user_id == user_id
        ).all()
    
    @staticmethod
    def get_course_with_structure(db: Session, course_id: int):
        """Get course with all chapters and topics in optimized query."""
        from app.models.course import Course, Chapter, Topic
        from sqlalchemy.orm import joinedload
        
        return db.query(Course).filter(
            Course.id == course_id
        ).options(
            joinedload(Chapter).joinedload(Topic)
        ).first()
    
    @staticmethod
    def get_user_dashboard_data(db: Session, user_id: int):
        """Get all dashboard data in optimized queries."""
        from app.models.course import UserAttempt, Course
        from app.models.scores import RetentionScore
        from app.models.ai import RemediationAssignment
        
        # Single query for user attempts with eager loading
        attempts = db.query(UserAttempt).filter(
            UserAttempt.user_id == user_id
        ).all()
        
        # Get retention scores in bulk
        retention_scores = db.query(RetentionScore).filter(
            RetentionScore.user_id == user_id
        ).all()
        
        # Get remedial assignments
        remedial = db.query(RemediationAssignment).filter(
            RemediationAssignment.user_id == user_id,
            RemediationAssignment.status == "active"
        ).all()
        
        return {
            "attempts": attempts,
            "retention_scores": retention_scores,
            "remedial": remedial
        }


def setup_connection_logging(engine):
    """Configure SQLAlchemy connection pool logging and optimizations."""
    
    @event.listens_for(pool.Pool, "connect")
    def receive_connect(dbapi_conn, connection_record):
        logger.debug(f"Database connection established: {id(dbapi_conn)}")
    
    @event.listens_for(pool.Pool, "close")
    def receive_close(dbapi_conn, connection_record):
        logger.debug(f"Database connection closed: {id(dbapi_conn)}")
    
    @event.listens_for(pool.Pool, "detach")
    def receive_detach(dbapi_conn, connection_record):
        logger.debug(f"Database connection detached: {id(dbapi_conn)}")


def configure_optimized_pool(database_url: str):
    """Configure optimized connection pool for production."""
    pool_config = {
        "pool_size": 10,
        "max_overflow": 20,
        "pool_pre_ping": True,
        "pool_recycle": 3600,
        "echo_pool": False,
    }
    return pool_config
