from datetime import datetime
import os
import sys
import shutil
import json

# 2. Adjust sys.path
# APP_DIR will be pandai-assessment-analytics/app
APP_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR) # Insert at the beginning to prioritize project modules

# Now import project modules
from analysis.section_one import generate_section_one
from analysis.section_two import generate_section_two
from analysis.section_three import generate_section_three

from app_types.misc import GenerateReportsRequestDict
# from utils.db_utils import get_report_s3_key, save_report_to_db # Commented out to remove sqlalchemy dependency for standalone run
from utils.df_utils import read_json_convert_to_df, replace_nan_with_none

# --- Mocking db.models.Report and db.db_conn.session to avoid sqlalchemy dependency from doc_utils ---
import types
# Create a dummy 'db' module and treat it as a package
if 'db' not in sys.modules:
    db_module = types.ModuleType('db')
    db_module.__path__ = [] # Crucial for Python to treat 'db' as a package
    sys.modules['db'] = db_module

# Create a dummy 'db.models' module
if 'db.models' not in sys.modules:
    sys.modules['db.models'] = types.ModuleType('db.models')

# Create a dummy 'Report' class on the dummy 'db.models' module
class DummyReport:
    pass
sys.modules['db.models'].Report = DummyReport

# Create a dummy 'db.db_conn' module
if 'db.db_conn' not in sys.modules:
    sys.modules['db.db_conn'] = types.ModuleType('db.db_conn')

# Create a dummy 'session' object on the dummy 'db.db_conn' module
class DummySession:
    def query(self, *args, **kwargs): return self # Make it chainable if methods are called on query result
    def filter(self, *args, **kwargs): return self
    def first(self, *args, **kwargs): return None # Or some other sensible default
    def add(self, *args, **kwargs): pass
    def commit(self, *args, **kwargs): pass
    def close(self, *args, **kwargs): pass

sys.modules['db.db_conn'].session = DummySession()
# --- End DB Mocking ---

# --- Mocking utils.s3_utils to avoid its dependencies (e.g., boto3) ---
# This assumes 'utils' is already loaded as a package when doc_utils imports it.
if 'utils.s3_utils' not in sys.modules:
    s3_utils_mock = types.ModuleType('utils.s3_utils')
    
    def dummy_generate_presigned_url_from_key(s3_key, expiration=3600):
        print(f"MOCK: generate_presigned_url_from_key called for {s3_key}") # logger not yet available
        return f"mocked_s3_url_for_{s3_key}"
    s3_utils_mock.generate_presigned_url_from_key = dummy_generate_presigned_url_from_key
    
    sys.modules['utils.s3_utils'] = s3_utils_mock
# --- End S3 Mocking ---

# --- Mocking utils.log_utils.logger to avoid structlog dependency ---
if 'utils.log_utils' not in sys.modules:
    log_utils_mock = types.ModuleType('utils.log_utils')
    
    class DummyLogger:
        def info(self, msg, *args, **kwargs):
            print(f"INFO: {msg}", *args, kwargs if kwargs else "")
        def error(self, msg, *args, **kwargs):
            print(f"ERROR: {msg}", *args, kwargs if kwargs else "")
        def warning(self, msg, *args, **kwargs):
            print(f"WARNING: {msg}", *args, kwargs if kwargs else "")
        def debug(self, msg, *args, **kwargs):
            print(f"DEBUG: {msg}", *args, kwargs if kwargs else "")

    log_utils_mock.logger = DummyLogger()
    sys.modules['utils.log_utils'] = log_utils_mock
# --- End Logger Mocking ---

from utils.doc_utils import convert_figs_to_png, generate_single_report, save_json, load_json
from utils.log_utils import logger
from utils.misc_utils import TMP_OUTPUT_DIR
# from utils.s3_utils import generate_presigned_url, upload_report_to_s3 # Removed S3
# from utils.assessment_svc import send_analytics_to_assessment_webhook # Removed webhook

from pdf_generator.section_one_viet import get_section1_figures
from pdf_generator.section_two_viet import get_section2_figures
from pdf_generator.section_three_viet import get_section3_figures

DEBUG_REPORTS_DIR = os.path.join(APP_DIR, "static/debug_reports") # Directory to store local reports

def process_analytics_debug(data: GenerateReportsRequestDict):
    orchestrator = AnalysisOrchestratorDebug(data)
    orchestrator.orchestrate_analysis()

# def get_debug_report_path(test_id: str, test_assignment_id: str, student_id: str):
#     # This function now retrieves the local file path stored in the 's3_key' field
#     # local_report_path = get_report_s3_key(test_id, test_assignment_id, student_id) # Commented out
#     # return local_report_path # Commented out
#
# # Commented out get_debug_report_path as it's not used in the main flow and depends on db_utils

class AnalysisOrchestratorDebug:
    def __init__(self, assignment_data: GenerateReportsRequestDict):
        self.data = assignment_data
        self.tmp_dir_name = f"{TMP_OUTPUT_DIR}/{datetime.now().strftime('%Y%m%d%H%M%S')}"
        self.debug_reports_root_dir = DEBUG_REPORTS_DIR

        # Ensure the main debug reports directory exists
        if not os.path.exists(self.debug_reports_root_dir):
            os.makedirs(self.debug_reports_root_dir)
        
        # Webhook URL is not used in debug mode
        # if assignment_data["webhook_url"]:
        #     self.webhook_url = assignment_data["webhook_url"]

    def create_tmp_dir(self):
        if not os.path.exists(self.tmp_dir_name):
            os.makedirs(self.tmp_dir_name)
        
        if not os.path.exists(self.tmp_dir_name + "/common"):
            os.makedirs(self.tmp_dir_name + "/common")
        
        for res in self.data["students_result"]:
            if not os.path.exists(self.tmp_dir_name + f"/learners/{res['user_id']}"):
                os.makedirs(self.tmp_dir_name + f"/learners/{res['user_id']}")
    
        # The report_output in tmp_dir is still used by generate_single_report
        if not os.path.exists(self.tmp_dir_name + f"/report_output"):
            os.makedirs(self.tmp_dir_name + f"/report_output")
    
    def cleanup_tmp_dir(self):
        if os.path.exists(self.tmp_dir_name):
            shutil.rmtree(self.tmp_dir_name)

    def orchestrate_analysis(self):
        try:
            logger.info(f"Starting DEBUG analysis for test")
            
            self.create_tmp_dir()

            df = read_json_convert_to_df(self.data)
            
            for user_id_loop_var in df['user_id'].unique():
                user_df = df[df['user_id']==user_id_loop_var].copy()

                section_one_dict = generate_section_one(user_df)
                section_one_dict_clean = replace_nan_with_none(section_one_dict)
                
                section_one_figures, section_one_dict = get_section1_figures(section_one_dict_clean)
                convert_figs_to_png(section_one_figures, f"{self.tmp_dir_name}/learners/{user_id_loop_var}")

                section_three_dict_incomplete = generate_section_three(user_df)
                section_three_dict = get_section3_figures(section_three_dict_incomplete)
                
                combined_dict_val = { # Renamed to avoid conflict if combined_dict is used later in a broader scope
                    "section_one": section_one_dict,
                    "section_three": section_three_dict
                }
                save_json(combined_dict_val, f"{self.tmp_dir_name}/learners/{user_id_loop_var}", "combined_dict.json")

            section_two_dict = generate_section_two(df)

            logger.info(f"Analysis complete, generating local reports")

            test_id = self.data["test_id"]
            test_assignment_id = self.data["test_assignment_id"]
            for res in self.data["students_result"]: 
                user_id = res["user_id"]
                user_score = res["total_score"]
                max_score = self.data["maximum_score"]
                datetime_generated = datetime.now()
                
                loaded_combined_dict = load_json(f"{self.tmp_dir_name}/learners/{user_id}/combined_dict.json")

                section_two_figures, section_two_text = get_section2_figures(section_two_dict, res["user_id"]) 
                convert_figs_to_png(section_two_figures, f"{self.tmp_dir_name}/learners/{user_id}")

                # generate_single_report saves to a path like f"{self.tmp_dir_name}/report_output/{user_id}_{test_id}_{datetime_generated.strftime('%Y%m%d%H%M%S')}.pdf"
                user_report_path_in_tmp = generate_single_report(
                    f"{self.tmp_dir_name}/common", 
                    f"{self.tmp_dir_name}/learners/{user_id}", 
                    user_id, 
                    datetime_generated, 
                    user_score,
                    max_score,
                    test_id,
                    loaded_combined_dict, # Use the loaded dictionary
                    os.path.join(APP_DIR, "static/report_template_vietnamese.docx"),
                    f"{self.tmp_dir_name}/report_output", # Output directory for the generated PDF
                    section_two_text
                )

                if user_report_path_in_tmp and os.path.exists(user_report_path_in_tmp):
                    report_filename = os.path.basename(user_report_path_in_tmp)
                    local_report_dir = os.path.join(self.debug_reports_root_dir, user_id, test_id, test_assignment_id)
                    if not os.path.exists(local_report_dir):
                        os.makedirs(local_report_dir)
                    
                    local_report_path = os.path.join(local_report_dir, report_filename)
                    
                    shutil.copy(user_report_path_in_tmp, local_report_path)
                    logger.info(f"Report for user {user_id} saved locally to: {local_report_path}")
                    
                    # save_report_to_db(user_id, test_id, test_assignment_id, datetime_generated, local_report_path) # Commented out
                else:
                    logger.error(f"Report generation failed for user {user_id} or file not found at {user_report_path_in_tmp if user_report_path_in_tmp else 'N/A'}")

            logger.info(f"Cleaning up tmp dir...")
            self.cleanup_tmp_dir()
        except Exception as e:
            logger.error(f"Error in DEBUG orchestrate_analysis: {e}", exc_info=True)
        finally:
            sys.stdout.flush()

# 5. Add if __name__ == "__main__": block
if __name__ == "__main__":
    sample_input_file_path = os.path.join(APP_DIR, "static/sample_inputs/input_data_batch_vietnamese.json")
    logger.info(f"Attempting to load sample data from: {sample_input_file_path}")
    
    try:
        with open(sample_input_file_path, 'r', encoding='utf-8') as f:
            loaded_data: GenerateReportsRequestDict = json.load(f)
        
        logger.info("Sample data loaded successfully. Starting debug processing...")
        process_analytics_debug(loaded_data)
        logger.info(f"Debug script finished. Reports should be in: {DEBUG_REPORTS_DIR}")
    except FileNotFoundError:
        logger.error(f"FATAL: Sample input file not found: {sample_input_file_path}")
        logger.error("Please ensure the file exists at the specified path.")
    except json.JSONDecodeError as jde:
        logger.error(f"FATAL: Error decoding JSON from: {sample_input_file_path}. Details: {jde}")
    except Exception as e_main:
        logger.error(f"FATAL: An unexpected error occurred in the main execution block: {e_main}", exc_info=True)