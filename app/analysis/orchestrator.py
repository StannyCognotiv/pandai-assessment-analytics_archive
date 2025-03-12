from utils.log_utils import logger

def process_analytics(data):
    orchestrator = AnalysisOrchestrator(data)
    orchestrator.orchestrate_analysis()


class AnalysisOrchestrator:
    def __init__(self, test_data):
        self.test_data = test_data

    def orchestrate_analysis(self):
        logger.info(f"Starting anlaysis for test with data {self.test_data}")
        pass