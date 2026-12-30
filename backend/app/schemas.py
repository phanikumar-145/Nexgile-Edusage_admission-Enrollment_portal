from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime

class Login(BaseModel):
    email: EmailStr
    password: str

class Register(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "Student"

class ApplicantCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: Optional[str] = None
    location: Optional[str] = None
    program_id: int
    application_status: str = "Submitted"

class ApplicantUpdate(ApplicantCreate):
    pass

class DocumentCreate(BaseModel):
    applicant_id: int
    document_name: str
    document_status: str = "Pending"

class DocumentUpdate(BaseModel):
    document_status: str

class ReviewCreate(BaseModel):
    applicant_id: int
    reviewer_name: Optional[str] = None
    academic_score: Optional[float] = None
    comments: Optional[str] = None
    review_status: str = "Pending"

class FinancialAidCreate(BaseModel):
    applicant_id: int
    aid_type: str
    requested_amount: float
    approved_amount: float = 0
    status: str = "Pending"

class FinancialAidUpdate(BaseModel):
    approved_amount: Optional[float] = None
    status: str

class CommunicationCreate(BaseModel):
    applicant_id: int
    message: str
    channel: str = "Email"
    status: str = "Sent"

class EventCreate(BaseModel):
    event_name: str
    event_date: datetime
    location: str
    capacity: int = 100
    registered_count: int = 0
