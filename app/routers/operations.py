from fastapi import APIRouter, HTTPException, Depends, status 
from sqlalchemy.orm import Session
from app import models, schemas, database
from app.dependencies import get_current_user
from app.iot_dependencies import verify_machine,verify_machine_heartbeat
from datetime import datetime,timedelta,timezone
from fastapi import BackgroundTasks
from fastapi import Request
import httpx
import asyncio
from app.database import SessionLocal

router = APIRouter(
    prefix="/ops",
    tags=['Machine operations']
)

@router.post("/punch", status_code=status.HTTP_200_OK)
def punch(
    data: schemas.PunchRequest,
    machine: models.Machine = Depends(verify_machine),
    db: Session = Depends(database.get_db)
):
    # Search for the card and ensure it belongs to the SAME arcade as the machine
    card = db.query(models.Card).filter(
        models.Card.card_id == data.card_id,
        models.Card.arcade_id == machine.arcade_id
    ).first()
    
    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Card doesn't exist or belongs to a different arcade branch"
        )

    if (card.role=='customer'):
        # Check if the card has enough funds
        if card.balance < machine.cost_per_play:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient balance. Cost: {machine.cost_per_play}, Balance: {card.balance}"
            )
        
        # Deduct balance
        card.balance -= machine.cost_per_play

    # Log the transaction
    punch_log = models.PunchHistory(
        card_id=card.card_id,
        machine_id=machine.id,
        arcade_id=machine.arcade_id, # Added to track which branch the punch happened at
        cost_at_time=machine.cost_per_play
    )

    db.add(punch_log)
    db.commit()
    db.refresh(card)

    return {
        "status": "success",
        "game": machine.name,
        "remaining_balance": card.balance
    }

@router.get("/card-status/{card_id}")
def get_card_status(
    card_id: str, 
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Ensures managers can only check cards belonging to their specific arcade
    card = db.query(models.Card).filter(
        models.Card.card_id == card_id,
        models.Card.arcade_id == current_user.arcade_id
    ).first()

    if not card:
        raise HTTPException(status_code=404, detail="Card not found in your arcade")

    return {
        "card_id": card.card_id,
        "owner": card.owner_name,
        "balance": card.balance,
        "contact": card.contact_no
    }   

@router.post("/h",status_code=status.HTTP_200_OK)
def h(
    ind:schemas.ms,
    db: Session = Depends(database.get_db)
):

    return ind.id


@router.post("/heartscan/{id}", status_code=status.HTTP_200_OK)
def heartscan(
    id: str,
    mac:schemas.heartbeat,
    db: Session = Depends(database.get_db),
    machine: models.Machine = Depends(verify_machine_heartbeat)  # already the verified machine
):
    now = datetime.now(timezone.utc)
    machine.last_seen = now
    machine.status = "online"
    db.commit()

    return {
        "machine_id": machine.id,   
        "status": "online",
        "last_seen": machine.last_seen
    }

@router.post("/heartbeat",status_code=status.HTTP_200_OK)
def heartbeat(
    request: Request,
    db : Session = Depends(database.get_db),
    machine:models.Machine= Depends(verify_machine_heartbeat)
    
):
    machine_id = machine.id
    machine = db.query(models.Machine).filter(
        models.Machine.id == machine_id
    ).first()
    machine.status="online"
    machine.last_seen= datetime.utcnow()

    stale=datetime.utcnow()-timedelta(minutes=31)
    db.query(models.Machine).filter(
        models.Machine.id!=machine.id,
        models.Machine.last_seen<stale,
        models.Machine.status=="online"
    ).update({"status":"offline"})

    db.commit()
    return {"status":"badiya hai"}

@router.post("/heartscan2")
async def heartscan(
    background_tasks: BackgroundTasks,
    db: Session = Depends(database.get_db),
    manager = Depends(get_current_user)
):
    machines = db.query(models.Machine).filter(
        models.Machine.ip_address.isnot(None)
    ).all()

    if not machines:
        raise HTTPException(status_code=404, detail="No machines with IP found")

    machine_data = [(m.id, m.ip_address) for m in machines]
    background_tasks.add_task(ping_all_esps, machine_data)

    return {
        "status": "ok",
        "message": f"Scanning {len(machine_data)} machines in background"
    }


# ─── BACKGROUND PING ─────────────────────────────────────────────────────────

async def ping_esp(machine_id: int, ip: str) -> dict:
    url = f"http://{ip}:{8080}/ping"
    
    try:
        print(url)
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(url)
            
            online = response.status_code == 200
    except Exception:
        online = False

    return {"id": machine_id, "online": online}


async def ping_all_esps(machine_data: list[tuple[int, str]]):
    

    tasks   = [ping_esp(mid, ip) for mid, ip in machine_data]
    results = await asyncio.gather(*tasks)

    db: Session = SessionLocal()
    try:
        now          = datetime.utcnow()
        stale_cutoff = now - timedelta(minutes=0)
        print(results)

        for result in results:
            machine = db.query(models.Machine).filter(
                models.Machine.id == result["id"]
            ).first()
            if not machine:
                continue

            if result["online"]:
                machine.status    = "online"
                machine.last_seen = now
            else:
                if machine.last_seen and machine.last_seen < stale_cutoff:
                    machine.status = "offline"
                    machine.last_seen=now

        db.commit()
    finally:
        db.close()

import time
from fastapi import FastAPI

@router.get("/time")
async def get_time():
    # Return Unix timestamp
    return {"now": int(time.time())}

@router.post("/tap-manager", status_code=status.HTTP_200_OK)
def tap_manager_card(
    data: schemas.PunchRequest,
    machine: models.Machine = Depends(verify_machine),
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)  # Auth dependency
):
    """
    Allows Managers and Admins to receive card details upon a physical tap.
    - Admins: Can view cards from any arcade.
    - Managers: Can only view cards belonging to their assigned arcade.
    """
    
    # 1. Start building the query
    query = db.query(models.Card).filter(models.Card.card_id == data.card_id)

    # 2. Apply Role-Based Access Control (RBAC)
    # If the user is NOT an admin, restrict them to their own arcade branch
    if current_user.role != "admin":
        if current_user.role != "manager":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail="Access denied: Unauthorized role"
            )
        
        # Manager specific check: Card must be in the manager's arcade
        query = query.filter(models.Card.arcade_id == current_user.arcade_id)

    card = query.first()

    if not card:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Card not found or access restricted to this branch"
        )

    return{"card_id": card.card_id}