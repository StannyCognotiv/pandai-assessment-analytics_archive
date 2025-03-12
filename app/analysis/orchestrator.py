from datetime import datetime
import os
from analysis.section_one import generate_section_one
from analysis.section_three import generate_section_three
from analysis.section_two import generate_section_two
from utils.misc_utils import TMP_OUTPUT_DIR
from utils.df_utils import read_json_convert_to_df, replace_nan_with_none, save_and_encode_json
from app_types.misc import GenerateReportsRequestDict
from utils.log_utils import logger

def process_analytics(data: GenerateReportsRequestDict):
    orchestrator = AnalysisOrchestrator(data)
    orchestrator.orchestrate_analysis()

class AnalysisOrchestrator:
    def __init__(self, assignment_data: GenerateReportsRequestDict):
        self.data = assignment_data
        self.tmp_dir_name = f"{TMP_OUTPUT_DIR}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

    def create_tmp_dir(self):
        if not os.path.exists(self.tmp_dir_name):
            os.makedirs(self.tmp_dir_name)
    
    def cleanup_tmp_dir(self):
        if os.path.exists(self.tmp_dir_name):
            for file in os.listdir(self.tmp_dir_name):
                file_path = os.path.join(self.tmp_dir_name, file)
                try:
                    if os.path.isfile(file_path):
                        os.unlink(file_path)
                except Exception as e:
                    logger.error(f"Error deleting file: {e}")
            os.removedirs(self.tmp_dir_name)


    def orchestrate_analysis(self):
        logger.info(f"Starting analysis for test")
        
        # Instantiate tmp dir for current run, ensuring unique dir for each run
        self.create_tmp_dir()

        df = read_json_convert_to_df(self.data)
        section_one_dict = generate_section_one(df)
        section_one_dict_clean = replace_nan_with_none(section_one_dict)
        section_two_dict = generate_section_two(df)
        section_three_dict = generate_section_three(df)
        output_dict = {
            "section_one": section_one_dict_clean,
            "section_two": section_two_dict,
            "section_three": section_three_dict
        }
        save_and_encode_json(output_dict, f"{self.tmp_dir_name}/test_output_all.json")
        logger.info(f"Analysis complete")

        # Cleanup tmp dir after analysis
        self.cleanup_tmp_dir()