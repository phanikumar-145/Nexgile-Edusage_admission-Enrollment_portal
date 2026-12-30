from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime
from .database import Base, engine, get_db
from .models import *
from .schemas import *
from .seed import seed_database

app = FastAPI(title="Nexgile EduSage Admission Portal", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173","http://127.0.0.1:5173","http://localhost:4200","http://127.0.0.1:4200"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)
    seed_database()

@app.get("/api/health")
def health():
    return {"status":"ok","service":"Nexgile EduSage API"}

@app.post("/api/auth/login")
def login(data: Login, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or user.password != data.password:
        raise HTTPException(401, "Invalid email or password")
    return {"token":f"demo-token-{user.id}", "user":{"id":user.id,"name":user.name,"email":user.email,"role":user.role}}

@app.post("/api/auth/register")
def register(data: Register, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(409, "Email already registered")
    user = User(name=data.name,email=data.email,password=data.password,role=data.role)
    db.add(user); db.commit(); db.refresh(user)
    return {"id":user.id,"name":user.name,"email":user.email,"role":user.role}

@app.get("/api/auth/me")
def me(email: str = Query(...), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == email).first()
    if not user: raise HTTPException(404,"User not found")
    return {"id":user.id,"name":user.name,"email":user.email,"role":user.role}

@app.get("/api/dashboard/stats")
def stats(db: Session = Depends(get_db)):
    total = db.query(Applicant).count()
    def count_status(status): return db.query(Applicant).filter(Applicant.application_status==status).count()
    return {
        "totalApplicants":total,
        "enrolledStudents":db.query(Applicant).filter(Applicant.enrolled==1).count(),
        "pendingApplications":count_status("Submitted"),
        "approvedApplications":count_status("Approved"),
        "rejectedApplications":count_status("Rejected"),
        "underReview":count_status("Under Review"),
        "waitlisted":count_status("Waitlisted"),
        "financialAidApplications":db.query(FinancialAid).count(),
        "totalPrograms":db.query(Program).count(),
        "statusChart":[{"name":s,"value":count_status(s)} for s in ["Submitted","Under Review","Approved","Rejected","Waitlisted"]],
        "programChart":[{"name":p.program_name,"value":db.query(Applicant).filter(Applicant.program_id==p.id).count()} for p in db.query(Program).all()],
        "aidChart":[{"name":s,"value":db.query(FinancialAid).filter(FinancialAid.status==s).count()} for s in ["Pending","Under Review","Approved","Rejected"]],
    }

@app.get("/api/dashboard/recent-applications")
def recent_applications(db: Session = Depends(get_db)):
    rows=db.query(Applicant).order_by(Applicant.application_date.desc()).limit(8).all()
    return [{"id":r.id,"full_name":r.full_name,"email":r.email,"status":r.application_status,"program":r.program.program_name if r.program else "","date":r.application_date.isoformat()} for r in rows]

@app.get("/api/applicants")
def applicants(search:Optional[str]=None, program_id:Optional[int]=None, status:Optional[str]=None, db:Session=Depends(get_db)):
    q=db.query(Applicant)
    if search:
        q=q.filter((Applicant.full_name.ilike(f"%{search}%"))|(Applicant.email.ilike(f"%{search}%")))
    if program_id: q=q.filter(Applicant.program_id==program_id)
    if status: q=q.filter(Applicant.application_status==status)
    rows=q.order_by(Applicant.application_date.desc()).all()
    return [{"id":r.id,"full_name":r.full_name,"email":r.email,"phone":r.phone,"location":r.location,"program_id":r.program_id,"program":r.program.program_name if r.program else "", "application_status":r.application_status,"application_date":r.application_date.isoformat(),"enrolled":bool(r.enrolled)} for r in rows]

@app.post("/api/applicants")
def create_applicant(data:ApplicantCreate, db:Session=Depends(get_db)):
    row=Applicant(**data.model_dump())
    db.add(row); db.commit(); db.refresh(row)
    return {"id":row.id,"message":"Applicant created successfully"}

@app.get("/api/applicants/{applicant_id}")
def applicant_detail(applicant_id:int,db:Session=Depends(get_db)):
    r=db.query(Applicant).filter(Applicant.id==applicant_id).first()
    if not r: raise HTTPException(404,"Applicant not found")
    return {"id":r.id,"full_name":r.full_name,"email":r.email,"phone":r.phone,"location":r.location,"program_id":r.program_id,"program":r.program.program_name if r.program else "", "application_status":r.application_status,"application_date":r.application_date.isoformat(),"documents":[{"id":d.id,"document_name":d.document_name,"document_status":d.document_status} for d in db.query(Document).filter(Document.applicant_id==r.id).all()], "reviews":[{"id":v.id,"reviewer_name":v.reviewer_name,"academic_score":v.academic_score,"comments":v.comments,"review_status":v.review_status} for v in db.query(Review).filter(Review.applicant_id==r.id).all()], "financial_aid":[{"id":a.id,"aid_type":a.aid_type,"requested_amount":a.requested_amount,"approved_amount":a.approved_amount,"status":a.status} for a in db.query(FinancialAid).filter(FinancialAid.applicant_id==r.id).all()], "communications":[{"id":c.id,"message":c.message,"channel":c.channel,"status":c.status,"created_at":c.created_at.isoformat()} for c in db.query(Communication).filter(Communication.applicant_id==r.id).all()]}

@app.put("/api/applicants/{applicant_id}")
def update_applicant(applicant_id:int,data:ApplicantUpdate,db:Session=Depends(get_db)):
    r=db.query(Applicant).filter(Applicant.id==applicant_id).first()
    if not r: raise HTTPException(404,"Applicant not found")
    for k,v in data.model_dump().items(): setattr(r,k,v)
    db.commit(); db.refresh(r)
    return {"id":r.id,"message":"Applicant updated successfully"}

@app.delete("/api/applicants/{applicant_id}")
def delete_applicant(applicant_id:int,db:Session=Depends(get_db)):
    r=db.query(Applicant).filter(Applicant.id==applicant_id).first()
    if not r: raise HTTPException(404,"Applicant not found")
    db.delete(r); db.commit()
    return {"message":"Applicant deleted successfully"}

@app.get("/api/programs")
def programs(db:Session=Depends(get_db)): return [{"id":p.id,"program_name":p.program_name,"department":p.department,"duration":p.duration,"description":p.description,"available_seats":p.available_seats} for p in db.query(Program).all()]

@app.get("/api/documents")
def documents(db:Session=Depends(get_db)):
    return [{"id":d.id,"applicant_id":d.applicant_id,"applicant":db.query(Applicant).filter(Applicant.id==d.applicant_id).first().full_name,"document_name":d.document_name,"document_status":d.document_status,"upload_date":d.upload_date.isoformat()} for d in db.query(Document).all()]

@app.post("/api/documents")
def create_document(data:DocumentCreate,db:Session=Depends(get_db)):
    r=Document(**data.model_dump()); db.add(r); db.commit(); db.refresh(r)
    return {"id":r.id,"message":"Document record added"}

@app.put("/api/documents/{document_id}")
def update_document(document_id:int,data:DocumentUpdate,db:Session=Depends(get_db)):
    r=db.query(Document).filter(Document.id==document_id).first()
    if not r: raise HTTPException(404,"Document not found")
    r.document_status=data.document_status; db.commit()
    return {"id":r.id,"message":"Document status updated"}

@app.get("/api/reviews")
def reviews(db:Session=Depends(get_db)):
    return [{"id":r.id,"applicant_id":r.applicant_id,"applicant":db.query(Applicant).filter(Applicant.id==r.applicant_id).first().full_name,"reviewer_name":r.reviewer_name,"academic_score":r.academic_score,"comments":r.comments,"review_status":r.review_status} for r in db.query(Review).all()]

@app.post("/api/reviews")
def create_review(data:ReviewCreate,db:Session=Depends(get_db)):
    r=Review(**data.model_dump()); db.add(r); db.commit(); db.refresh(r)
    return {"id":r.id,"message":"Review created"}

@app.put("/api/reviews/{review_id}")
def update_review(review_id:int,data:ReviewCreate,db:Session=Depends(get_db)):
    r=db.query(Review).filter(Review.id==review_id).first()
    if not r: raise HTTPException(404,"Review not found")
    for k,v in data.model_dump().items(): setattr(r,k,v)
    db.commit(); return {"id":r.id,"message":"Review updated"}

@app.get("/api/students")
def students(search:Optional[str]=None,db:Session=Depends(get_db)):
    q=db.query(Applicant).filter((Applicant.application_status=="Approved")|(Applicant.enrolled==1))
    if search: q=q.filter(Applicant.full_name.ilike(f"%{search}%"))
    return [{"id":r.id,"full_name":r.full_name,"email":r.email,"phone":r.phone,"location":r.location,"program":r.program.program_name if r.program else "", "enrollment_status":"Enrolled" if r.enrolled else "Admitted","application_status":r.application_status} for r in q.all()]

@app.post("/api/students")
def enroll_student(data:dict,db:Session=Depends(get_db)):
    r=db.query(Applicant).filter(Applicant.id==data["applicant_id"]).first()
    if not r: raise HTTPException(404,"Applicant not found")
    r.enrolled=1; r.application_status="Approved"; db.commit()
    return {"id":r.id,"message":"Student enrolled successfully"}

@app.get("/api/financial-aid")
def financial_aid(db:Session=Depends(get_db)):
    return [{"id":a.id,"applicant_id":a.applicant_id,"applicant":db.query(Applicant).filter(Applicant.id==a.applicant_id).first().full_name,"aid_type":a.aid_type,"requested_amount":a.requested_amount,"approved_amount":a.approved_amount,"status":a.status} for a in db.query(FinancialAid).all()]

@app.post("/api/financial-aid")
def create_aid(data:FinancialAidCreate,db:Session=Depends(get_db)):
    r=FinancialAid(**data.model_dump()); db.add(r); db.commit(); db.refresh(r)
    return {"id":r.id,"message":"Aid application created"}

@app.put("/api/financial-aid/{aid_id}")
def update_aid(aid_id:int,data:FinancialAidUpdate,db:Session=Depends(get_db)):
    r=db.query(FinancialAid).filter(FinancialAid.id==aid_id).first()
    if not r: raise HTTPException(404,"Financial aid record not found")
    r.status=data.status
    if data.approved_amount is not None: r.approved_amount=data.approved_amount
    db.commit(); return {"id":r.id,"message":"Financial aid status updated"}

@app.get("/api/communications")
def communications(db:Session=Depends(get_db)):
    return [{"id":c.id,"applicant_id":c.applicant_id,"applicant":db.query(Applicant).filter(Applicant.id==c.applicant_id).first().full_name,"message":c.message,"channel":c.channel,"status":c.status,"created_at":c.created_at.isoformat()} for c in db.query(Communication).order_by(Communication.created_at.desc()).all()]

@app.post("/api/communications")
def create_communication(data:CommunicationCreate,db:Session=Depends(get_db)):
    r=Communication(**data.model_dump()); db.add(r); db.commit(); db.refresh(r)
    return {"id":r.id,"message":"Communication record created"}

@app.get("/api/events")
def events(db:Session=Depends(get_db)):
    return [{"id":e.id,"event_name":e.event_name,"event_date":e.event_date.isoformat(),"location":e.location,"capacity":e.capacity,"registered_count":e.registered_count} for e in db.query(Event).all()]

@app.post("/api/events")
def create_event(data:EventCreate,db:Session=Depends(get_db)):
    r=Event(**data.model_dump()); db.add(r); db.commit(); db.refresh(r)
    return {"id":r.id,"message":"Event created"}

@app.put("/api/events/{event_id}")
def update_event(event_id:int,data:EventCreate,db:Session=Depends(get_db)):
    r=db.query(Event).filter(Event.id==event_id).first()
    if not r: raise HTTPException(404,"Event not found")
    for k,v in data.model_dump().items(): setattr(r,k,v)
    db.commit(); return {"id":r.id,"message":"Event updated"}

@app.delete("/api/events/{event_id}")
def delete_event(event_id:int,db:Session=Depends(get_db)):
    r=db.query(Event).filter(Event.id==event_id).first()
    if not r: raise HTTPException(404,"Event not found")
    db.delete(r); db.commit(); return {"message":"Event deleted"}

@app.post("/api/events/{event_id}/register")
def register_event(event_id:int,db:Session=Depends(get_db)):
    r=db.query(Event).filter(Event.id==event_id).first()
    if not r: raise HTTPException(404,"Event not found")
    if r.registered_count>=r.capacity: raise HTTPException(409,"Event is full")
    r.registered_count+=1; db.commit(); return {"message":"Registered successfully","registered_count":r.registered_count}

@app.get("/api/analytics/overview")
def analytics_overview(db:Session=Depends(get_db)):
    total=db.query(Applicant).count(); approved=db.query(Applicant).filter(Applicant.application_status=="Approved").count(); enrolled=db.query(Applicant).filter(Applicant.enrolled==1).count()
    return {"totalApplications":total,"completionRate":round((approved/total*100) if total else 0,1),"approvalRate":round((approved/total*100) if total else 0,1),"enrollmentRate":round((enrolled/total*100) if total else 0,1),"geographical":[{"name":location,"value":count} for location,count in db.query(Applicant.location,func.count(Applicant.id)).group_by(Applicant.location).all()],"financialAid":{"total":db.query(FinancialAid).count(),"approved":db.query(FinancialAid).filter(FinancialAid.status=="Approved").count(),"amount":sum(a.requested_amount or 0 for a in db.query(FinancialAid).all())}}

@app.get("/api/analytics/programs")
def analytics_programs(db:Session=Depends(get_db)):
    return [{"name":p.program_name,"applications":db.query(Applicant).filter(Applicant.program_id==p.id).count()} for p in db.query(Program).all()]

@app.get("/api/analytics/applications")
def analytics_applications(db:Session=Depends(get_db)):
    return [{"name":status,"value":db.query(Applicant).filter(Applicant.application_status==status).count()} for status in ["Submitted","Under Review","Approved","Rejected","Waitlisted"]]

@app.get("/api/notifications")
def notifications(db:Session=Depends(get_db)):
    return [{"id":1,"title":"Pending document reviews","message":f"{db.query(Document).filter(Document.document_status=='Pending').count()} documents need attention","type":"warning"},{"id":2,"title":"Applications under review","message":f"{db.query(Applicant).filter(Applicant.application_status=='Under Review').count()} applications pending","type":"info"},{"id":3,"title":"Enrollment reminders","message":"Review approved applicants for enrollment","type":"success"}]

@app.post("/api/chatbot")
def chatbot(payload:dict):
    message=(payload.get("message") or "").lower()
    answers=[
        ("process","Admission process: submit an application, upload documents, complete the review, and accept an approved offer."),
        ("document","Required documents include academic transcripts, recommendations, certificates, test scores and identity proof."),
        ("financial|aid|scholarship","Financial aid options include Merit Scholarship, Need-Based Aid and Sports Scholarship."),
        ("program","We offer B.Tech Computer Science, MBA, B.Sc Data Science, B.Com Finance and M.Tech Artificial Intelligence."),
        ("enroll","After approval, accepted applicants confirm enrollment and receive student onboarding details."),
        ("status","To check application status, open the applicant profile or contact the admissions office."),
    ]
    import re
    for pattern,answer in answers:
        if re.search(pattern,message): return {"response":answer}
    return {"response":"I can help with admissions, programs, application status, documents, financial aid and enrollment. Please ask one of these questions."}
