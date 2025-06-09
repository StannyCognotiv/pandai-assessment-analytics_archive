from datetime import datetime
import os
import subprocess
import json
from typing import Dict, List, Any
from matplotlib import pyplot as plt
from docxtpl import DocxTemplate, InlineImage
from docx.shared import Mm
from dotenv import load_dotenv
from app_types.misc import GenerateReportsRequestDict
from db.models import Report
from db.db_conn import session

load_dotenv()

OUTPUT_DOC = "output.docx"
OUTPUT_PDF = 'output.pdf'
IMAGE_PATH = os.path.abspath("img.jpg")

def convert_figs_to_png(figures: Dict[str, plt.Figure], output_dir: str):
    """Convert a Figure to PNG"""
    for fig_title, fig in figures.items():
        fig.savefig(f"{output_dir}/{fig_title}.png")

def save_json(data_dict: Dict[str, Any], output_dir: str, file_name: str):
    """
    Saves a dictionary as a JSON file to the specified directory.

    Args:
        data_dict (Dict[str, Any]): The dictionary to save.
        output_dir (str): The directory where the JSON file will be saved.
        file_name (str): The name of the JSON file (with .json extension).

    Raises:
        ValueError: If the file_name does not end with '.json'.
        OSError: If the output directory does not exist and cannot be created.
    """
    if not file_name.endswith('.json'):
        raise ValueError("The file name must end with '.json'")
    
    # Ensure the output directory exists
    os.makedirs(output_dir, exist_ok=True)
    
    # Full path to save the JSON file
    file_path = os.path.join(output_dir, file_name)
    
    # Save the dictionary as a JSON file
    with open(file_path, 'w', encoding='utf-8') as json_file:
        json.dump(data_dict, json_file, indent=4)
    
    print(f"JSON file saved successfully at: {file_path}")


def load_json(filepath: str) -> Dict[str, Any]:
    """
    Loads a JSON file and returns its contents as a dictionary.

    Args:
        filepath (str): The full path to the JSON file.

    Returns:
        Dict[str, Any]: The content of the JSON file as a dictionary.

    Raises:
        FileNotFoundError: If the specified JSON file does not exist.
        json.JSONDecodeError: If the JSON file is invalid or cannot be parsed.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"The file '{filepath}' does not exist.")
    
    # Load and parse the JSON file
    with open(filepath, 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)
    
    return data


def generate_single_report(common_images_dir: str, users_images_dir: str, learner_id: str, datetime_generated: datetime, learner_score: int, max_score: int, test_id: str, combined_dict: Dict, template_path: str, output_dir: str, section_two_text: Dict = None):
    image_size = 150
    doc = DocxTemplate(template_path)
    docx_report_path = f"{output_dir}/{learner_id}_report.docx"
    pdf_report_path = f"{output_dir}/{learner_id}_report.pdf"
    
    context = {
        "cover_page": {
            "test_name": "",
            "test_datetime": "",
            "student_name": "",
            "student_id": "",
            "date_generated": ""
        },
        "section_one": {
            "basic_summary": {
                "score": "",
            },
            "percent_correct_by_topic": {
                "graph": "",
                "best_topic": "",
                "worst_topic": ""
            },
            "percent_correct_by_topic_and_subtopic": {
                "graph": "",
                "band_one": "",
                "band_two": "",
                "band_three": "",
                "band_four": "",
                "band_five": "",

            },
            "percent_correct_by_complexity_and_type": {
                "graph": "",
            },
            "time_by_topic": {
                "graph": "",
            },
            "time_by_topic_and_subtopic": {
                "graph": "",
            },
        },
        "section_two": {
            "percentile_percent_correct_overall": "",
            "percentile_percent_correct_by_topic": "",
            "percentile_percent_correct_by_subtopic": "",
            "percentile_time_spent_overall": "",
            "percentile_time_spent_by_topic": "",
            "percentile_time_spent_by_subtopic": "",
            "notice": "",
            "notice_info": "",
        },
        "section_three": {
            "weakest_topics": "",
            "weakest_metric": "",
            "studying_techniques": []
        }
    }

    
    # Cover Page
    context["cover_page"]["test_name"] = test_id # To change
    context["cover_page"]["test_datetime"] = "" # To change
    context["cover_page"]["student_name"] = learner_id # To change
    context["cover_page"]["student_id"] = learner_id
    context["cover_page"]["date_generated"] = datetime_generated.strftime("%Y-%m-%d")

    # Section One
    context["section_one"]["basic_summary"]["score"] = f"{learner_score} / {max_score}"

    context["section_one"]["percent_correct_by_topic"]["graph"] = InlineImage(doc, f"{users_images_dir}/percent_correct_by_topic.png", width=Mm(image_size))
    context["section_one"]["percent_correct_by_topic"]["best_topic"] = combined_dict['section_one']['best_worst_topics']['best_subject']
    context["section_one"]["percent_correct_by_topic"]["worst_topic"] = combined_dict['section_one']['best_worst_topics']['worst_subject']
    
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["graph"] = InlineImage(doc, f"{users_images_dir}/percent_correct_by_topic_and_subtopic.png", width=Mm(image_size))
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["band_one"] = combined_dict['section_one']['topic_strength_bands']['band_one']
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["band_two"] = combined_dict['section_one']['topic_strength_bands']['band_two']
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["band_three"] = combined_dict['section_one']['topic_strength_bands']['band_three']
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["band_four"] = combined_dict['section_one']['topic_strength_bands']['band_four']
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["band_five"] = combined_dict['section_one']['topic_strength_bands']['band_five']

    context["section_one"]["percent_correct_by_complexity_and_type"]["graph"] = InlineImage(doc, f"{users_images_dir}/percent_correct_by_complexity_and_type.png", width=Mm(image_size))

    context["section_one"]["time_by_topic"]["graph"] = InlineImage(doc, f"{users_images_dir}/time_spent_by_topic.png", width=Mm(image_size))
    context["section_one"]["time_by_topic_and_subtopic"]["graph"] = InlineImage(doc, f"{users_images_dir}/time_spent_by_topic_and_subtopic.png", width=Mm(image_size))

    # Section Two
    context["section_two"]["percentile_percent_correct_overall"] = InlineImage(doc, f"{users_images_dir}/percentile_percent_correct_overall.png", width=Mm(image_size))
    context["section_two"]["percentile_percent_correct_by_topic"] = InlineImage(doc, f"{users_images_dir}/percentile_percent_correct_by_topic.png", width=Mm(image_size))
    context["section_two"]["percentile_percent_correct_by_subtopic"] = InlineImage(doc, f"{users_images_dir}/percentile_percent_correct_by_subtopic.png", width=Mm(image_size))
    context["section_two"]["percentile_time_spent_overall"] = InlineImage(doc, f"{users_images_dir}/percentile_time_spent_overall.png", width=Mm(image_size))
    context["section_two"]["percentile_time_spent_by_topic"] = InlineImage(doc, f"{users_images_dir}/percentile_time_spent_topic.png", width=Mm(image_size))
    context["section_two"]["percentile_time_spent_by_subtopic"] = InlineImage(doc, f"{users_images_dir}/percentile_time_spent_by_subtopic.png", width=Mm(image_size))
    
    # Populate notice text if provided
    if section_two_text:
        context["section_two"]["notice"] = section_two_text.get("notice", "")
        context["section_two"]["notice_info"] = section_two_text.get("notice_info", "")

    # Section Three
    context["section_three"]["weakest_topics"] = combined_dict['section_three']['weakest_subtopics_string']
    context["section_three"]["weakest_metric"] = combined_dict['section_three']["recommendation"]["name"]
    context["section_three"]["studying_techniques"] = combined_dict['section_three']["recommendation"]["methods"]

    doc.render(context)
    doc.save(docx_report_path)

    convert_to_pdf(docx_report_path, output_dir)

    # Return path to PDF 
    return pdf_report_path


def convert_to_pdf(docx_path: str, pdf_output_path: str):
    """Convert DOCX to PDF using LibreOffice (`soffice`) in headless mode"""
    try:
        subprocess.run(
            ['soffice', '--headless', '--convert-to', 'pdf', '--outdir', pdf_output_path, docx_path],
            check=True
        )
        print("PDF conversion successful!")
    except subprocess.CalledProcessError as e:
        print(f"Error converting DOCX to PDF: {e}")
