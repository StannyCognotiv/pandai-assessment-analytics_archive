from fastapi import FastAPI, BackgroundTasks, HTTPException
from psycopg2 import OperationalError
from sqlalchemy import text
from app_types.responses import GenerateReportsResponse, GetReportResponse, HealthResponse
from app_types.requests import GenerateReportsRequest
from analysis.orchestrator_viet import get_report_url, process_analytics_viet 
from db.db_conn import session
from utils.log_utils import logger

app = FastAPI()

@app.get("/health", response_model=HealthResponse)
def health_check():
    logger.info("Health check called")
    try:
        session.execute(text("SELECT 1"))
        db_status = "Database is connected"
    except OperationalError:
        db_status = "Database connection failed"

    return {
        "message": "Server is alive!",
        "database_connection_status": db_status
    }

@app.post("/generate-reports", response_model=GenerateReportsResponse)
async def generate_reports(data: GenerateReportsRequest, background_tasks: BackgroundTasks):
    logger.info(f"Queueing analysis for test with test ID {data.test_id}")
    background_tasks.add_task(process_analytics_viet, data.model_dump())
    
    return GenerateReportsResponse(
        message="Report generation started successfully.",
        status="SUCCESS",
        test_id=data.test_id
    )


@app.get("/get-report/{test_id}/{test_assignment_id}/{learner_id}", response_model=GetReportResponse)
def get_report(test_id: str, test_assignment_id: str, learner_id: str):
    report_url = get_report_url(test_id, test_assignment_id, learner_id)
    if not report_url:
        raise HTTPException(status_code=404, detail="Report not found or not generated yet.")
    return GetReportResponse(
        message="Report generated successfully.",
        status="SUCCESS",
        s3_report_url=report_url
    )