import requests
from utils.log_utils import logger

def send_analytics_to_assessment_webhook(webhook_url: str, test_assignment_id: str, user_id: str, report_url: str):
    logger.info(f"Sending webhook to Assessment")
    payload = {
        "type": "assessment-analysis:completed",
        "data": {
            "test_assignment_id": test_assignment_id,
            "user_id": user_id,
            "report_url": report_url
        }
    }

    response = requests.post(webhook_url, json=payload)

    if response.status_code != 200:
        logger.error(f"Failed to send webhook to Assessment: {response.text}")
    else:
        logger.info(f"Webhook sent to Assessment successfully: {response.text}")