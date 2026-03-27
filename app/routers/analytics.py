from typing import Optional

from fastapi import APIRouter, Depends, HTTPException,Query
from sqlalchemy.orm import  Session
from sqlalchemy import func
from datetime import datetime, timedelta, timezone

from starlette import status
from app import models, database, schemas
from app.dependencies import get_current_user

router = APIRouter(prefix="/analytics", tags=['Dashboard Analytics'])

@router.get("/dashboard-summary")
def get_dashboard_summary(
    arcade_id: Optional[str] = Query(None), # Admin can pass ?arcade_id=X
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    privileged_roles = {'admin', 'administrator'}
    
    # Logic to determine which arcade we are looking at
    if current_user.role not in privileged_roles:
        # Managers are locked to their own ID
        target_arcade_id = current_user.arcade_id
    else:
        # Admins use the query param if provided, otherwise it stays None (Global)
        target_arcade_id = arcade_id

    # 1. Total Revenue
    rev_query = db.query(func.sum(models.RechargeHistory.amount))
    if target_arcade_id:
        rev_query = rev_query.join(models.Card, models.RechargeHistory.card_id == models.Card.card_id)\
                             .filter(models.Card.arcade_id == target_arcade_id)
    total_revenue = rev_query.scalar() or 0.0

    # 2. Total Transactions (Punches)
    punch_query = db.query(func.count(models.PunchHistory.id))
    if target_arcade_id:
        punch_query = punch_query.filter(models.PunchHistory.arcade_id == target_arcade_id)
    total_punches = punch_query.scalar() or 0

    # 3. Active Players (Last 2 hours)
    time_threshold = datetime.now(timezone.utc) - timedelta(hours=2)
    active_query = db.query(func.count(models.PunchHistory.card_id.distinct())).filter(
        models.PunchHistory.timestamp >= time_threshold
    )
    if target_arcade_id:
        active_query = active_query.filter(models.PunchHistory.arcade_id == target_arcade_id)
    active_players = active_query.scalar() or 0

    return {
        "arcade_id": target_arcade_id if target_arcade_id else "All Arcades",
        "total_revenue": total_revenue,
        "total_transactions": total_punches,
        "active_players": active_players
    }
    
@router.get("/revenue-trends")
def get_revenue_trends(
    arcade_id: Optional[str] = Query(None),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    privileged_roles = {'admin', 'administrator'}
    today = datetime.now(timezone.utc).date()
    hour_col = func.extract('hour', models.RechargeHistory.timestamp)
    
    # Decide filter
    if current_user.role not in privileged_roles:
        target_arcade_id = current_user.arcade_id
    else:
        target_arcade_id = arcade_id

    query = db.query(
        hour_col.label('hour'),
        func.sum(models.RechargeHistory.amount).label('revenue')
    ).filter(func.date(models.RechargeHistory.timestamp) == today)

    # Apply Join and Filter only if an arcade_id is involved
    if target_arcade_id:
        query = query.join(models.Card, models.RechargeHistory.card_id == models.Card.card_id)\
                     .filter(models.Card.arcade_id == target_arcade_id)

    trends = query.group_by(hour_col).order_by(hour_col).all()
    
    return [{"hour": f"{int(t.hour)}:00", "revenue": t.revenue} for t in trends]    

@router.get("/logs", response_model=schemas.LoginLogResponse)
def get_login_logs(
    user_id: Optional[int] = Query(None),
    username: Optional[str] = Query(None),
    arcade_id: Optional[str] = Query(None),
    login_status: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user) # Added auth
):
    # 1. Strict Role Check
    privileged_roles = {'admin', 'administrator'}
    if current_user.role not in privileged_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="Access denied. Only administrators can view system logs."
        )

    query = db.query(models.LoginLog)

    # 2. Filtering Logic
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

    # 3. Finalize Data
    total = query.count()
    results = query.order_by(models.LoginLog.timestamp.desc()).limit(limit).all()
    
    return {"logs": results, "total_count": total}