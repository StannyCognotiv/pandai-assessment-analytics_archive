from pydantic import BaseModel


class GenerateReportsRequest(BaseModel):
    test_id: str