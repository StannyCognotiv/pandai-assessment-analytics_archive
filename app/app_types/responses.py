from pydantic import BaseModel


class HealthResponse(BaseModel):
    message: str
    database_connection_status: str

class GenerateReportsResponse(BaseModel):
    message: str
    status: str
    test_id: str

class GetReportResponse(BaseModel):
    message: str
    status: str
    s3_report_url: str
