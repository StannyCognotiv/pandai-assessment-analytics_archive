from datetime import datetime
import os
import sys
import shutil
from analysis.section_one import generate_section_one
from analysis.section_two import generate_section_two
from analysis.section_three import generate_section_three

from app_types.misc import GenerateReportsRequestDict
from utils.db_utils import get_report_s3_key, save_report_to_db
from utils.df_utils import read_json_convert_to_df, replace_nan_with_none 
from utils.doc_utils import convert_figs_to_png, generate_single_report, save_json, load_json
from utils.log_utils import logger
from utils.misc_utils import TMP_OUTPUT_DIR
from utils.s3_utils import generate_presigned_url, upload_report_to_s3
from utils.assessment_svc import send_analytics_to_assessment_webhook

from pdf_generator.section_one_viet import get_section1_figures
from pdf_generator.section_two_viet import get_section2_figures
from pdf_generator.section_three_viet import get_section3_figures


def process_analytics_viet(data: GenerateReportsRequestDict):
    orchestrator = AnalysisOrchestratorViet(data)
    orchestrator.orchestrate_analysis()

def get_report_url(test_id: str, test_assignment_id: str, student_id: str):
    report_key = get_report_s3_key(test_id, test_assignment_id, student_id)

    return generate_presigned_url(report_key)


class AnalysisOrchestratorViet:
    def __init__(self, assignment_data: GenerateReportsRequestDict):
        self.data = assignment_data
        self.tmp_dir_name = f"{TMP_OUTPUT_DIR}/{datetime.now().strftime('%Y%m%d%H%M%S')}"

        if assignment_data["webhook_url"]:
            self.webhook_url = assignment_data["webhook_url"]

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
            shutil.rmtree(self.tmp_dir_name)

    def orchestrate_analysis(self):
        try:
            logger.info(f"Starting analysis for test")
            
            # Instantiate tmp dir for current run, ensuring unique dir for each run
            self.create_tmp_dir()

            df = read_json_convert_to_df(self.data)
            
            for user_id in df['user_id'].unique():
                user_df = df[df['user_id']==user_id].copy()

                # generate section one contents
                section_one_dict = generate_section_one(user_df)
                section_one_dict_clean = replace_nan_with_none(section_one_dict)
                
                section_one_figures, section_one_dict = get_section1_figures(section_one_dict_clean)
                convert_figs_to_png(section_one_figures, f"{self.tmp_dir_name}/learners/{user_id}")

                # generate section three contents
                section_three_dict_incomplete = generate_section_three(user_df)
                section_three_dict = get_section3_figures(section_three_dict_incomplete)
                
                # save dictionaries from section one and three to json
                combined_dict = {
                    "section_one": section_one_dict,
                    "section_three": section_three_dict
                }
                save_json(combined_dict, f"{self.tmp_dir_name}/learners/{user_id}", "combined_dict.json")

            # generate section 2 contents
            section_two_dict = generate_section_two(df)

            logger.info(f"Analysis complete, converting to PDF")

            test_id = self.data["test_id"]
            test_assignment_id = self.data["test_assignment_id"]
            for res in self.data["students_result"]: 
                user_id = res["user_id"]
                user_score = res["total_score"]
                max_score = self.data["maximum_score"]
                datetime_generated = datetime.now() 
                test_id = self.data["test_id"]
                combined_dict = load_json(f"{self.tmp_dir_name}/learners/{user_id}/combined_dict.json")

                section_two_figures, section_two_text = get_section2_figures(section_two_dict, res["user_id"]) 
                convert_figs_to_png(section_two_figures, f"{self.tmp_dir_name}/learners/{user_id}")

                user_report_path = generate_single_report(f"{self.tmp_dir_name}/common", 
                                                          f"{self.tmp_dir_name}/learners/{user_id}", 
                                                          user_id, 
                                                          datetime_generated, 
                                                          user_score, 
                                                          max_score, 
                                                          test_id, 
                                                          combined_dict,
                                                          "static/report_template_vietnamese.docx",
                                                          f"{self.tmp_dir_name}/report_output",
                                                          section_two_text)

                s3_key = upload_report_to_s3(user_report_path, user_id, test_id, test_assignment_id, datetime_generated)
                
                save_report_to_db(user_id, test_id, test_assignment_id, datetime_generated, s3_key)

                # Send webhook to pandai assessment service
                if self.webhook_url:
                    report_url = get_report_url(test_id, test_assignment_id, user_id)
                    send_analytics_to_assessment_webhook(self.webhook_url, test_assignment_id, user_id, report_url, res["attempt_no"])

            # Cleanup tmp dir after analysis
            logger.info(f"Cleaning up tmp dir...")
            self.cleanup_tmp_dir()
        finally:
            sys.stdout.flush()