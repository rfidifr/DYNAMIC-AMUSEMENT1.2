from datetime import datetime, timezone

from fastapi import APIRouter,Depends,HTTPException,status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app import models,schemas,database
from app.dependencies import get_current_user
from app.security import create_secretkey

router =APIRouter(
    prefix="/manager",
    tags=["manager operations"]
)

@router.post("/create_card",status_code=status.HTTP_201_CREATED,response_model=schemas.CardResponse)
def create_card(
    card_data: schemas.CardCreate,
    db:Session = Depends(database.get_db),
    current_user : models.User = Depends(get_current_user)
):
    if current_user.role not in ['manager','admin','administrator']:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,details="permission denied")
    
    new_card = models.Card(**card_data.model_dump(), arcade_id=current_user.arcade_id)
    db.add(new_card)
    try:
         db.commit()
         db.refresh(new_card)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Card ID already exists. Please use a unique card_id."
        )

    return {
    "message": "card created successfully",
    "card_id": new_card.card_id,
    "owner_name": new_card.owner_name,
    "contact_no": new_card.contact_no,
    "balance": new_card.balance
    }


@router.get("/view_card/{card_id}")
def view_card(
    card_id: str,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role not in ['manager','admin','administrator']:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="permission denied")

    card = db.query(models.Card).filter(
        models.Card.card_id == card_id,
        models.Card.arcade_id == current_user.arcade_id
    ).first()

    if not card:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="card not found")

    return card

@router.put("/recharge")

def recharge(
    data:schemas.RechargeRequest,
    current_user: models.User=Depends(get_current_user),
    db:Session=Depends(database.get_db)

):
    if current_user.role not in ['manager','admin','administrator']:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="permission denied")
    
    card=db.query(models.Card).filter(
        models.Card.card_id==data.card_id,
        models.Card.arcade_id==current_user.arcade_id
    ).first()

    if not card:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="card not found")
    
    card.balance+=data.amount

    log=models.RechargeHistory(card_id=card.card_id,amount=data.amount)
    db.add(log)
    db.commit()
    return {"message":"recharge successful","new balance":card.balance}

@router.put("/refund")

def refund(
    data:schemas.RefundRequest,
    db:Session = Depends(database.get_db),
    current_user : models.User=Depends(get_current_user),

):
    card=db.query(models.Card).filter(
        models.Card.card_id==data.card_id,
        models.Card.arcade_id==current_user.arcade_id
    ).first()

    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="card doesn't exist or not linked to this arcade"

        )
    refund_amount=card.balance

    card.balance=0

    refund_log=models.RechargeHistory(
        card_id=card.card_id,
        amount=-refund_amount
    )
    db.add(refund_log)
    db.commit()

    return {
        "message": "Refund processed successfully",
        "card_id": card.card_id,
        "refunded_amount": refund_amount,
        "new_balance": 0.0
    }

@router.get("/punch_history",status_code=status.HTTP_200_OK)
def punch_history(
    current_user:models.User=Depends(get_current_user),
    db:Session = Depends(database.get_db)
):
    if current_user.role not in ['manager','admin','administrator']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail= "unautherized access"
        )
    hist=db.query(models.PunchHistory).filter(models.PunchHistory.arcade_id== current_user.arcade_id).all()

    return hist





@router.delete("/cards/{card_id}",status_code=status.HTTP_200_OK)
def delete_card(
    card_id: str, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role not in ['manager','admin','administrator']:
          raise HTTPException(status_code=403, detail="Unauthorized")
        
    # 1. Fetch the card
    card = db.query(models.Card).filter(models.Card.card_id == card_id).first()
    
    # 2. Check if it exists
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Card with ID {card_id} not found."
        )
    
    # 3. Perform the deletion
    try:
        db.delete(card)
        db.commit()
        return {"message": f"Card {card_id} and its associated data have been deleted successfully."}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error deleting card. Check if there are active dependencies."
        )
        
@router.post("/cards/replace", response_model=schemas.CardReplaceResponse, status_code=status.HTTP_200_OK)
def replace_card(
    request: schemas.CardReplaceRequest, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role not in ['manager', 'admin', 'administrator']:
         raise HTTPException(status_code=403, detail="Unauthorized")
    old_card = db.query(models.Card).filter(models.Card.card_id == request.old_card_id).first()
    if not old_card:
        raise HTTPException(status_code=404, detail="Original card not found in database.")

    # 2. Verify New Card is actually NEW (not already assigned)
    existing_check = db.query(models.Card).filter(models.Card.card_id == request.new_card_id).first()
    if existing_check:
        raise HTTPException(status_code=400, detail="The new card ID is already active for another user.")

    try:
        # 3. Create the replacement Card object
        new_card = models.Card(
            card_id=request.new_card_id,
            owner_name=old_card.owner_name,
            contact_no=old_card.contact_no,
            balance=old_card.balance, # Transfer the money
            arcade_id=old_card.arcade_id,
            issue_data=datetime.now(timezone.utc)
        )
        db.add(new_card)

        # 4. Migrate History (Update all old IDs to new IDs)
        db.query(models.RechargeHistory).filter(
            models.RechargeHistory.card_id == request.old_card_id
        ).update({"card_id": request.new_card_id})
        
        db.query(models.PunchHistory).filter(
            models.PunchHistory.card_id == request.old_card_id
        ).update({"card_id": request.new_card_id})

        # 5. Log the action (Audit Trail)
        log_entry = models.LoginLog(
            username=old_card.owner_name,
            status=f"REPLACEMENT: {request.reason} | {request.old_card_id} -> {request.new_card_id}"
        )
        db.add(log_entry)

        # 6. Remove the old card
        db.delete(old_card)

        db.commit()

        return {
            "message": "Card replacement successful",
            "old_card_id": request.old_card_id,
            "new_card_id": request.new_card_id,
            "owner_name": new_card.owner_name,
            "transferred_balance": new_card.balance
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail="Internal transfer error. Please check database logs.")  

          