from fastapi import Depends, APIRouter, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm, OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app import models, security, database

router = APIRouter(tags=["login"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

from datetime import datetime

@router.post("/token", tags=["Authentication"])
def login_for_access_token(
    db: Session = Depends(database.get_db), 
    form_data: OAuth2PasswordRequestForm = Depends()
):
    # 1. Fetch user
    user = db.query(models.User).filter(models.User.username == form_data.username).first()
    
    # 2. Verify existence and password
    if not user or not security.verify_password(form_data.password, user.hashed_password):
        # --- LOG FAILED ATTEMPT ---
        new_log = models.LoginLog(
            username=form_data.username, 
            status="failed", 
            timestamp=datetime.utcnow()
        )
        db.add(new_log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 3. ENFORCE ROLE LOGIC
    if user.role == "manager" and not user.arcade_id:
        # --- LOG BLOCKED ACCESS ---
        new_log = models.LoginLog(
            username=user.username, 
            status="blocked_no_arcade", 
            timestamp=datetime.utcnow()
        )
        db.add(new_log)
        db.commit()

        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Manager account is not assigned to an arcade. Contact Admin."
        )

    # --- LOG SUCCESSFUL LOGIN ---
    success_log = models.LoginLog(
        username=user.username, 
        status="success", 
        timestamp=datetime.utcnow()
    )
    db.add(success_log)
    
    # Optional: Update 'last_login' on the user record itself
    user.last_login = datetime.utcnow()
    
    db.commit() # Save the log and the timestamp update

    # 4. Generate JWT
    access_token = security.create_access_token(
        data={
            "sub": user.username, 
            "role": user.role, 
            "arcade_id": user.arcade_id
        }
    )
    
    return {"access_token": access_token, "token_type": "bearer"}