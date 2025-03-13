from models import Report
from db_conn import session
from datetime import date
from dotenv import load_dotenv
import os

load_dotenv()

def seed_database():
    if os.getenv("ENV") != "DEV":
        print("Seeding is only needed in development environment.")
        return
    
    if session.query(Report).count() == 0:
        print("Seeding initial data...")
        
        sample_reports = [
            Report(learner_id="sample_learner_id1", test_id="sample_test_id_1", test_assignment_id="sample_assignment_id_1", s3_key="sample_key_1", uploaded_at=date.today()),
            Report(learner_id="sample_learner_id2", test_id="sample_test_id_1", test_assignment_id="sample_assignment_id_1", s3_key="sample_key_2", uploaded_at=date.today()),
        ]
        
        session.add_all(sample_reports)
        session.commit()
        print("Database seeded successfully!")
    else:
        print("Database already has data. Skipping seeding.")
    
    session.close()

if __name__ == "__main__":
    seed_database()
