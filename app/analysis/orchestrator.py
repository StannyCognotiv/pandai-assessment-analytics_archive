from datetime import datetime
import os
import sys
from analysis.section_one import generate_section_one
from analysis.section_three import generate_section_three
from analysis.section_two import generate_section_two
from utils.db_utils import get_report_s3_key, save_report_to_db
from utils.s3_utils import generate_presigned_url, upload_report_to_s3
from utils.doc_utils import convert_figs_to_png, generate_single_report
from pdf_generator.section_one import get_section1_figures
from pdf_generator.section_two import get_section2_figures
from utils.misc_utils import TMP_OUTPUT_DIR
from utils.df_utils import read_json_convert_to_df, replace_nan_with_none 
from app_types.misc import GenerateReportsRequestDict
from utils.log_utils import logger

def process_analytics(data: GenerateReportsRequestDict):
    orchestrator = AnalysisOrchestrator(data)
    orchestrator.orchestrate_analysis()

def get_report_url(test_id: str, test_assignment_id: str, student_id: str):
    report_key = get_report_s3_key(test_id, test_assignment_id, student_id)

    return generate_presigned_url(report_key)

class AnalysisOrchestrator:
    def __init__(self, assignment_data: GenerateReportsRequestDict):
        self.data = assignment_data
        self.tmp_dir_name = f"{TMP_OUTPUT_DIR}_{datetime.now().strftime('%Y%m%d%H%M%S')}"

    def create_tmp_dir(self):
        if not os.path.exists(self.tmp_dir_name):
            os.makedirs(self.tmp_dir_name)
        
        if not os.path.exists(self.tmp_dir_name + "/common"):
            os.makedirs(self.tmp_dir_name + "/common")
        
        for res in self.data["students_result"]:
            if not os.path.exists(self.tmp_dir_name + f"/learners/{res['user_id']}"):
                os.makedirs(self.tmp_dir_name + f"/learners/{res['user_id']}")
    
        for res in self.data["students_result"]:
            if not os.path.exists(self.tmp_dir_name + f"/report_output"):
                os.makedirs(self.tmp_dir_name + f"/report_output")
    
    def cleanup_tmp_dir(self):
        if os.path.exists(self.tmp_dir_name):
            os.system(f"rm -rf {self.tmp_dir_name}")


    def orchestrate_analysis(self):
        try:
            logger.info(f"Starting analysis for test")
            
            # Instantiate tmp dir for current run, ensuring unique dir for each run
            self.create_tmp_dir()

            df = read_json_convert_to_df(self.data)
            section_one_dict = generate_section_one(df)
            section_one_dict_clean = replace_nan_with_none(section_one_dict)
            section_two_dict = generate_section_two(df)
            section_three_dict = generate_section_three(df)
            analysis_dict = {
                "section_one": section_one_dict_clean,
                "section_two": section_two_dict,
                "section_three": section_three_dict
            }
            logger.info(f"Analysis complete, converting to PDF")

            section_one_figures = get_section1_figures(analysis_dict["section_one"])
            convert_figs_to_png(section_one_figures, f"{self.tmp_dir_name}/common")

            test_id = self.data["test_id"]
            test_assignment_id = self.data["test_assignment_id"]
            for res in self.data["students_result"]: 
                learner_id = res["user_id"]
                learner_score = list(filter(lambda x: x["user_id"] == learner_id, self.data["students_result"]))[0] 
                max_score = self.data["maximum_score"]
                datetime_generated = datetime.now() 
                test_id = self.data["test_id"]

                section_two_figures = get_section2_figures(analysis_dict["section_two"], res["user_id"]) 
                convert_figs_to_png(section_two_figures, f"{self.tmp_dir_name}/learners/{learner_id}")

                user_report_path = generate_single_report(f"{self.tmp_dir_name}/common", f"{self.tmp_dir_name}/learners/{learner_id}", learner_id, datetime_generated, learner_score, max_score, test_id, analysis_dict["section_three"], f"{self.tmp_dir_name}/report_output")

                s3_key = upload_report_to_s3(user_report_path, learner_id, test_id, test_assignment_id, datetime_generated)
                
                save_report_to_db(learner_id, test_id, test_assignment_id, datetime_generated, s3_key)

            # Cleanup tmp dir after analysis
            logger.info(f"Cleaning up tmp dir...")
            self.cleanup_tmp_dir()
        finally:
            sys.stdout.flush()