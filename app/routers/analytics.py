from typing import Optional

from fastapi import APIRouter, Depends, HTTPException,Query
from sqlalchemy.orm import  Session
from sqlalchemy import func
from datetime import datetime, timedelta, timezone
from app import models, database, schemas
from app.dependencies import get_current_user

router = APIRouter(prefix="/analytics", tags=['Dashboard Analytics'])

@router.get("/dashboard-summary")
def get_dashboard_summary(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Use a set for faster, cleaner role checking
    privileged_roles = {'admin', 'administrator'}
    is_admin = current_user.role in privileged_roles
    arcade_filter = current_user.arcade_id

    # 1. Total Revenue
    # We join with Card ONLY if it's a manager to filter by their arcade
    rev_query = db.query(func.sum(models.RechargeHistory.amount))
    if not is_admin:
        rev_query = rev_query.join(models.Card, models.RechargeHistory.card_id == models.Card.card_id)\
                             .filter(models.Card.arcade_id == arcade_filter)
    
    total_revenue = rev_query.scalar() or 0.0

    # 2. Total Transactions
    punch_query = db.query(func.count(models.PunchHistory.id))
    if not is_admin:
        punch_query = punch_query.filter(models.PunchHistory.arcade_id == arcade_filter)
    total_punches = punch_query.scalar() or 0

    # 3. Active Players
    time_threshold = datetime.now(timezone.utc) - timedelta(hours=2)
    active_query = db.query(func.count(models.PunchHistory.card_id.distinct())).filter(
        models.PunchHistory.timestamp >= time_threshold
    )
    if not is_admin:
        active_query = active_query.filter(models.PunchHistory.arcade_id == arcade_filter)
    active_players = active_query.scalar() or 0

    return {
        "total_revenue": total_revenue,
        "total_transactions": total_punches,
        "active_players": active_players,
        "system_health": "Optimal"
    }

@router.get("/revenue-trends")
def get_revenue_trends(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Fetch hourly revenue for the current day
    today = datetime.now(timezone.utc).date()
    
    query = db.query(
        func.extract('hour', models.RechargeHistory.timestamp).label('hour'),
        func.sum(models.RechargeHistory.amount).label('revenue')
    ).filter(func.date(models.RechargeHistory.timestamp) == today)

    if current_user.role != "administrator":
        query = query.join(models.Card).filter(models.Card.arcade_id == current_user.arcade_id)

    trends = query.group_by('hour').order_by('hour').all()
    
    # Format for Frontend Charts
    return [{"hour": f"{int(t.hour)}:00", "revenue": t.revenue} for t in trends]


@router.get("/logs", response_model=schemas.LoginLogResponse, tags=["Admin - Logging"])
def get_login_logs(
    user_id: Optional[int] = Query(None),
    username: Optional[str] = Query(None),
    arcade_id: Optional[str] = Query(None),
    login_status: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(database.get_db)
):
    query = db.query(models.LoginLog)

    # Filtering Logic
    if arcade_id:
        query = query.join(models.User, models.User.username == models.LoginLog.username)\
                     .filter(models.User.arcade_id == arcade_id)

    if user_id:
        user_record = db.query(models.User).filter(models.User.id == user_id).first()
        if user_record:
            query = query.filter(models.LoginLog.username == user_record.username)
        else:
            return {"logs": [], "total_count": 0}

    if username:
        query = query.filter(models.LoginLog.username.ilike(f"%{username}%"))

    if login_status:
        query = query.filter(models.LoginLog.status == login_status)

    # Get total count before applying limit/order
    total = query.count()

    # Apply ordering and limit
    results = query.order_by(models.LoginLog.timestamp.desc()).limit(limit).all()
    
    return {"logs": results, "total_count": total}