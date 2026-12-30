from datetime import datetime, timedelta
from .database import SessionLocal
from .models import User, Program, Applicant, Document, Review, FinancialAid, Communication, Event, AuditLog

def seed_database():
    db = SessionLocal()
    try:
        if db.query(Program).count() == 0:
            programs = [
                Program(program_name="B.Tech Computer Science", department="Engineering", duration="4 Years", description="Software, AI and computing foundations.", available_seats=120),
                Program(program_name="MBA", department="Management", duration="2 Years", description="Leadership, finance and business strategy.", available_seats=80),
                Program(program_name="B.Sc Data Science", department="Science", duration="3 Years", description="Analytics, statistics and machine learning.", available_seats=100),
                Program(program_name="B.Com Finance", department="Commerce", duration="3 Years", description="Accounting, taxation and financial markets.", available_seats=90),
                Program(program_name="M.Tech Artificial Intelligence", department="Engineering", duration="2 Years", description="Advanced AI and deep learning.", available_seats=60),
            ]
            db.add_all(programs); db.flush()

            users = [
                User(name="Admin User", email="admin@nexgile.com", password="admin123", role="Administrator"),
                User(name="Priya Sharma", email="reviewer@nexgile.com", password="review123", role="Reviewer"),
                User(name="Aarav Kumar", email="student@nexgile.com", password="student123", role="Student"),
                User(name="Meera Iyer", email="officer@nexgile.com", password="officer123", role="Admission Officer"),
            ]
            db.add_all(users)

            names = ["Aarav Sharma","Diya Patel","Vivaan Reddy","Ananya Iyer","Arjun Nair","Myra Gupta","Reyansh Singh","Saanvi Das","Ishaan Mehta","Avni Joshi","Krish Rao","Kavya Menon","Aditya Verma","Aditi Bose","Sai Narayanan"]
            locations = ["Mumbai","Bengaluru","Delhi","Chennai","Hyderabad","Pune","Kolkata","Jaipur","Ahmedabad","Lucknow","Coimbatore","Kochi","Nagpur","Bhopal","Indore"]
            statuses = ["Submitted","Under Review","Approved","Rejected","Waitlisted"]
            applicants = []
            for i, name in enumerate(names):
                applicants.append(Applicant(
                    full_name=name, email=f"{name.lower().replace(' ','.')}@example.com",
                    phone=f"+91 98765 {10000+i}", location=locations[i],
                    program_id=(i % 5) + 1,
                    application_status=statuses[i % len(statuses)],
                    application_date=datetime.utcnow() - timedelta(days=(i * 3) + 1),
                    enrolled=1 if i % 5 == 2 else 0))
            db.add_all(applicants); db.flush()

            doc_names = ["Academic transcripts","Recommendations","Certificates","Test scores","Identity proof"]
            documents = []
            for i in range(10):
                documents.append(Document(applicant_id=i+1, document_name=doc_names[i % len(doc_names)],
                    document_status=["Pending","Submitted","Verified","Rejected"][i % 4]))
            db.add_all(documents)

            comments = ["Strong academic record.","Good analytical potential.","Interview performance needs review.",
                        "Relevant project experience.","Excellent subject knowledge.","Meets entrance criteria."]
            reviews = []
            for i in range(10):
                reviews.append(Review(applicant_id=i+1, reviewer_name=["Priya Sharma","Rahul Menon","Sneha Kapoor"][i%3],
                    academic_score=72 + i*2, comments=comments[i%len(comments)],
                    review_status=["Pending","Completed","Approved","Rejected"][i%4]))
            db.add_all(reviews)

            aid_types = ["Merit Scholarship","Need-Based Aid","Sports Scholarship"]
            aid_statuses = ["Pending","Under Review","Approved","Rejected"]
            aid = []
            for i in range(8):
                aid.append(FinancialAid(applicant_id=i+1, aid_type=aid_types[i%3],
                    requested_amount=50000+(i*15000), approved_amount=40000+(i*10000) if i%4==2 else 0,
                    status=aid_statuses[i%4]))
            db.add_all(aid)

            channels = ["Email","SMS","Portal"]
            communications = []
            for i in range(12):
                communications.append(Communication(applicant_id=(i%15)+1,
                    message=["Document reminder","Application received","Review scheduled","Admission decision","Enrollment reminder"][i%5],
                    channel=channels[i%3], status="Sent"))
            db.add_all(communications)

            events = [
                Event(event_name="Admission Orientation", event_date=datetime.utcnow()+timedelta(days=7), location="Main Auditorium", capacity=200, registered_count=145),
                Event(event_name="Campus Visit", event_date=datetime.utcnow()+timedelta(days=12), location="University Campus", capacity=80, registered_count=52),
                Event(event_name="Scholarship Awareness", event_date=datetime.utcnow()+timedelta(days=20), location="Online", capacity=300, registered_count=210),
                Event(event_name="Online Admission Webinar", event_date=datetime.utcnow()+timedelta(days=25), location="Microsoft Teams", capacity=500, registered_count=380),
                Event(event_name="Student Counseling Session", event_date=datetime.utcnow()+timedelta(days=30), location="Counseling Center", capacity=50, registered_count=37),
            ]
            db.add_all(events)
            db.add(AuditLog(user_name="Admin User", action="System Seed", description="Initial demonstration data created"))
            db.commit()
    finally:
        db.close()
