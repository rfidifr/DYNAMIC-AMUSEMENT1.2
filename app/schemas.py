import datetime

from pydantic import BaseModel, ConfigDict, Field,constr
from typing import List, Optional,Annotated
from .models import MachineStatus

# --- CARD SCHEMAS ---
class CardBase(BaseModel):
    card_id: str = Field(..., min_length=0, max_length=8)
    owner_name: str
    contact_no: str = Field(..., min_length=10, max_length=10)
    

class CardCreate(CardBase):
    balance: int= Field(gt=0)
<<<<<<< HEAD
    arcade_id: Optional[str] = None 
=======
    membership :str
    payment_type :str 
    
>>>>>>> 59de0b8 (final_shayad)
    pass

class CardResponse(CardBase):
    balance: float
  

    class Config:
        from_attributes = True

# --- TRANSACTION SCHEMAS ---
class RechargeRequest(BaseModel):
    card_id: str
    amount: float = Field(..., gt=100) # Must be greater than 0

class PunchRequest(BaseModel):
    card_id: str
    machine_id: str
    
   
# 1. The individual Log Schema
class LoginLogSchema(BaseModel):
    # Use ConfigDict for Pydantic v2 to handle SQLAlchemy objects
    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    status: str
    # Ensure this matches your DB (TIMESTAMPTZ or TIMESTAMP)
    timestamp: datetime.datetime 

# 2. The Final Response Schema
class LoginLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    logs: List[LoginLogSchema]
    total_count: int
# --- USER & AUTH SCHEMAS ---
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None
    role: Optional[str] = None
    arcade_id: Optional[str] = None

class RefundRequest(BaseModel):
    card_id: str
    reason: Optional[str] = "Customer request"  

class MachineCreate(BaseModel):
    id:str
    name:str
    status:MachineStatus
    cost_per_play:float
    arcade_id:str
    ip_address : str
    

class MachineResponse(BaseModel):
    id: str
    name: str
    cost_per_play: float
    message: Optional[str] = "Machine created successfully"

class machinedetailsResponse(BaseModel):
    id: str
    name: str
    cost_per_play: float
    status: MachineStatus
    

class Manager_Create(BaseModel):
    username:str
    password:str
    arcade_id:str
    phone_number:Annotated[str,Field(min_length=10, max_length=15, pattern=r'^\+?\d{10,15}$')]

class Manager_Create_Response(BaseModel):
   username:str
   id:int
   arcade_id:str

class Find_Manager(BaseModel):
    username:str
    id:int
class Manager_Response(BaseModel):
    username:str
    arcade_id:str
    phone_number:str
  
    id:int
    

class CardReplaceRequest(BaseModel):
    old_card_id: str = Field(..., min_length=8, description="The ID of the lost or damaged card")
    new_card_id: str = Field(..., min_length=8, description="The ID of the fresh RFID card")
    reason: str = Field(..., description="Reason: e.g., 'Lost', 'Damaged', 'Malfunction'")

# Schema for the Response (Output)
class CardReplaceResponse(BaseModel):
    message: str
    old_card_id: str
    new_card_id: str
    owner_name: str
    transferred_balance: float
    
    model_config = ConfigDict(from_attributes=True)

class ms(BaseModel):
    id:str

class heartbeat(BaseModel):
    id:str
