from sqlalchemy import Column, Integer, String, Float, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String, nullable=False)

class Program(Base):
    __tablename__ = "programs"
    id = Column(Integer, primary_key=True)
    program_name = Column(String, nullable=False)
    department = Column(String, nullable=False)
    duration = Column(String, nullable=False)
    description = Column(Text)
    available_seats = Column(Integer, default=0)
    applicants = relationship("Applicant", back_populates="program")

class Applicant(Base):
    __tablename__ = "applicants"
    id = Column(Integer, primary_key=True)
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False)
    phone = Column(String)
    location = Column(String)
    program_id = Column(Integer, ForeignKey("programs.id"))
    application_status = Column(String, default="Submitted")
    application_date = Column(DateTime, default=datetime.utcnow)
    enrolled = Column(Integer, default=0)
    program = relationship("Program", back_populates="applicants")

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"))
    document_name = Column(String, nullable=False)
    document_status = Column(String, default="Pending")
    upload_date = Column(DateTime, default=datetime.utcnow)

class Review(Base):
    __tablename__ = "reviews"
    id = Column(Integer, primary_key=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"))
    reviewer_name = Column(String)
    academic_score = Column(Float)
    comments = Column(Text)
    review_status = Column(String, default="Pending")

class FinancialAid(Base):
    __tablename__ = "financial_aid"
    id = Column(Integer, primary_key=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"))
    aid_type = Column(String)
    requested_amount = Column(Float)
    approved_amount = Column(Float, default=0)
    status = Column(String, default="Pending")

class Communication(Base):
    __tablename__ = "communications"
    id = Column(Integer, primary_key=True)
    applicant_id = Column(Integer, ForeignKey("applicants.id"))
    message = Column(Text)
    channel = Column(String)
    status = Column(String, default="Sent")
    created_at = Column(DateTime, default=datetime.utcnow)

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True)
    event_name = Column(String, nullable=False)
    event_date = Column(DateTime)
    location = Column(String)
    capacity = Column(Integer, default=100)
    registered_count = Column(Integer, default=0)

class AuditLog(Base):
    __tablename__ = "audit_logs"
    id = Column(Integer, primary_key=True)
    user_name = Column(String)
    action = Column(String)
    description = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
