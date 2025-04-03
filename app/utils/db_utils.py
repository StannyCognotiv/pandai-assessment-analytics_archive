from datetime import datetime
from db.models import Report
from db.db_conn import session


def save_report_to_db(learner_id: str, test_id: str, test_assignment_id: str, datetime_generated: datetime, s3_key: str):
    """
    Save a learner's report to the database.

    :param learner_id: Learner's unique identifier.
    :param test_id: Test ID.
    :param test_assignment_id: Test Assignment ID.
    :param datetime_generated: Datetime the report was generated.
    :param s3_key: S3 key of the uploaded report.
    """
    try: 
        report = Report(
            learner_id=learner_id,
            test_id=test_id,
            test_assignment_id=test_assignment_id,
            s3_key=s3_key,
            uploaded_at=datetime_generated
        )
        session.merge(report)
        session.commit()
        
    except Exception as e:
        print(f"Error saving report to database: {e}")
        session.rollback()
        return None
    
def get_report_s3_key(test_id: str, test_assignment_id: str, student_id: str):
    report = session.query(Report).filter_by(test_id=test_id, test_assignment_id=test_assignment_id, learner_id=student_id).first()
    if report is None:
        return None
    return report.s3_key