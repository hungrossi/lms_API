from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List

from app.db.database import get_db
from app.core.security import get_current_manager
from app.models.user import User, UserRole
from app.models.scores import RetentionScore
from app.models.course import UserAttempt
from app.schemas.admin import TeamMemberRisk, AnalyticsWeaknessResponse

router = APIRouter(prefix="/manager", tags=["Manager Portal"])


@router.get("/team/overview", response_model=dict)
async def get_team_overview(
    current_user: dict = Depends(get_current_manager),
    db: Session = Depends(get_db)
):
    """
    Get team-sized KPIs and risk distributions.
    SELECTs based on manager's org_id.
    """
    manager_id = current_user["user_id"]
    manager = db.query(User).filter(User.id == manager_id).first()
    
    if not manager or not manager.org_id:
        return {
            "total_team_members": 0,
            "high_risk": 0,
            "medium_risk": 0,
            "low_risk": 0,
            "average_retention": 0
        }
    
    # Get all team members
    team_members = db.query(User).filter(User.org_id == manager.org_id).all()
    total_members = len(team_members)
    
    # Get risk distribution
    team_ids = [member.id for member in team_members]
    risk_scores = db.query(RetentionScore).filter(
        RetentionScore.user_id.in_(team_ids)
    ).all()
    
    high_risk = len([r for r in risk_scores if r.risk_level == "high"])
    medium_risk = len([r for r in risk_scores if r.risk_level == "medium"])
    low_risk = len([r for r in risk_scores if r.risk_level == "low"])
    
    avg_retention = db.query(func.avg(RetentionScore.retention_percentage)).filter(
        RetentionScore.user_id.in_(team_ids)
    ).scalar() or 0
    
    return {
        "total_team_members": total_members,
        "high_risk": high_risk,
        "medium_risk": medium_risk,
        "low_risk": low_risk,
        "average_retention": float(avg_retention)
    }


@router.get("/team/risk", response_model=List[TeamMemberRisk])
async def get_team_risk(
    current_user: dict = Depends(get_current_manager),
    db: Session = Depends(get_db)
):
    """
    Get list of team members sorted by risk level.
    Pulls from users and retention_scores.
    """
    manager_id = current_user["user_id"]
    manager = db.query(User).filter(User.id == manager_id).first()
    
    if not manager or not manager.org_id:
        return []
    
    team_members = db.query(User).filter(User.org_id == manager.org_id).all()
    team_ids = [member.id for member in team_members]
    
    # Get latest retention scores for each user
    risk_data = []
    for member in team_members:
        latest_score = db.query(RetentionScore).filter(
            RetentionScore.user_id == member.id
        ).order_by(RetentionScore.week_number.desc()).first()
        
        if latest_score:
            risk_data.append(
                TeamMemberRisk(
                    user_id=member.id,
                    username=member.username,
                    risk_level=latest_score.risk_level,
                    retention_score=latest_score.retention_percentage
                )
            )
    
    # Sort by risk level (high > medium > low)
    risk_order = {"high": 0, "medium": 1, "low": 2}
    risk_data.sort(key=lambda x: (risk_order.get(x.risk_level, 3), -x.retention_score))
    
    return risk_data


@router.get("/team/analytics", response_model=dict)
async def get_team_analytics(
    current_user: dict = Depends(get_current_manager),
    db: Session = Depends(get_db)
):
    """
    Get team-wide Bloom accuracy and 6-week retention trends.
    """
    manager_id = current_user["user_id"]
    manager = db.query(User).filter(User.id == manager_id).first()
    
    if not manager or not manager.org_id:
        return {
            "bloom_accuracy": {},
            "retention_trend": []
        }
    
    team_members = db.query(User).filter(User.org_id == manager.org_id).all()
    team_ids = [member.id for member in team_members]
    
    # Get retention trends for last 6 weeks
    retention_trends = db.query(RetentionScore).filter(
        RetentionScore.user_id.in_(team_ids),
        RetentionScore.week_number >= func.max(RetentionScore.week_number) - 5
    ).all()
    
    trend_by_week = {}
    for score in retention_trends:
        week = score.week_number
        if week not in trend_by_week:
            trend_by_week[week] = []
        trend_by_week[week].append(score.retention_percentage)
    
    retention_trend = [
        {
            "week": week,
            "average_retention": sum(scores) / len(scores)
        }
        for week, scores in sorted(trend_by_week.items())
    ]
    
    return {
        "bloom_accuracy": {},  # Would aggregate from attempt_details in real implementation
        "retention_trend": retention_trend
    }
