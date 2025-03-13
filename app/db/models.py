from datetime import datetime
from sqlalchemy import Column, DateTime, String
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Report(Base):
    __tablename__ = "reports"

    learner_id = Column(String, primary_key=True)
    test_id = Column(String, primary_key=True)
    test_assignment_id = Column(String, primary_key=True)
    s3_key = Column(String, unique=True, nullable=False)  # S3 object path
    uploaded_at = Column(DateTime, default=datetime.now())
