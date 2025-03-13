from datetime import datetime
import os
import subprocess
from typing import Dict, List
from matplotlib import pyplot as plt
from docxtpl import DocxTemplate, InlineImage
from docx.shared import Mm
from dotenv import load_dotenv
from app_types.misc import GenerateReportsRequestDict
from db.models import User
from db.db_conn import session

load_dotenv()

OUTPUT_DOC = "output.docx"
OUTPUT_PDF = 'output.pdf'
IMAGE_PATH = os.path.abspath("img.jpg")

def convert_figs_to_png(figures: Dict[str, plt.Figure], output_dir: str):
    print(figures)
    """Convert a Figure to PNG"""
    for fig_title, fig in figures.items():
        fig.savefig(f"{output_dir}/{fig_title}.png")

def fetch_data():
    """Fetch data using SQLAlchemy"""
    user = session.query(User).first()
    if user:
        return {"name": user.name, "date": user.date.strftime("%Y-%m-%d"), "description": user.description}
    return None

def generate_single_report(common_images_dir: str, users_images_dir: str, learner_id: str, datetime_generated: datetime, learner_score: int, max_score: int, test_id: str, section_three_data, output_dir: str):
    image_size = 150
    doc = DocxTemplate("static/report_template.docx")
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
            "basic_summary": "",
            "percent_correct_by_topic_and_subtopic": {
                "graph": "",
                "best_topics": [],
                "worst_topics": []
            },
            "percent_correct_by_complexity_and_type": {
                "graph": "",
                "best_topics": [],
                "worst_topics": []
            },
            "time_by_topic": {
                "graph": "",
                "best_topics": [],
                "worst_topics": []
            },
            "time_by_complexity_and_type": {
                "graph": "",
                "best_topics": [],
                "worst_topics": []
            },
            "overall_summary": {
                "awareness_bands": "",
                "topic_strength_bands": ""
            }
        },
        "section_two": {
            "percentile_percent_correct_overall": "",
            "percentile_percent_correct_by_subtopic": "",
            "percentile_time_spent_overall": "",
            "percentile_time_spent_by_subtopic": "",
        },
        "section_three": {
            "weakest_topics": [],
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
    context["section_one"]["basic_summary"]: f"{learner_score} / {max_score}"
    
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["graph"] = InlineImage(doc, f"{common_images_dir}/percent_correct_by_topic_and_subtopic.png", width=Mm(image_size))
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["best_topics"] = []
    context["section_one"]["percent_correct_by_topic_and_subtopic"]["worst_topics"] = []

    context["section_one"]["percent_correct_by_complexity_and_type"]["graph"] = InlineImage(doc, f"{common_images_dir}/percent_correct_by_complexity_and_type.png", width=Mm(image_size))
    context["section_one"]["percent_correct_by_complexity_and_type"]["best_topics"] = []
    context["section_one"]["percent_correct_by_complexity_and_type"]["worst_topics"] = []

    context["section_one"]["time_by_topic"]["graph"] = InlineImage(doc, f"{common_images_dir}/time_spent_by_topic_and_subtopic.png", width=Mm(image_size))
    context["section_one"]["time_by_topic"]["best_topics"] = []
    context["section_one"]["time_by_topic"]["worst_topics"] = []

    context["section_one"]["time_by_complexity_and_type"]["graph"] = InlineImage(doc, f"{common_images_dir}/time_spent_by_complexity_and_type.png", width=Mm(image_size))
    context["section_one"]["time_by_complexity_and_type"]["best_topics"] = []
    context["section_one"]["time_by_complexity_and_type"]["worst_topics"] = []

    context["section_one"]["overall_summary"]["awareness_bands"] = InlineImage(doc, f"{common_images_dir}/awareness_bands.png", width=Mm(image_size))
    context["section_one"]["overall_summary"]["topic_strength_bands"] = InlineImage(doc, f"{common_images_dir}/topic_strength_bands.png", width=Mm(image_size))

    # Section Two
    context["section_two"]["percentile_percent_correct_overall"] = InlineImage(doc, f"{users_images_dir}/percentile_percent_correct_overall.png", width=Mm(image_size))
    context["section_two"]["percentile_percent_correct_by_subtopic"] = InlineImage(doc, f"{users_images_dir}/percentile_percent_correct_by_subtopic.png", width=Mm(image_size))
    context["section_two"]["percentile_time_spent_overall"] = InlineImage(doc, f"{users_images_dir}/percentile_time_spent_overall.png", width=Mm(image_size))
    context["section_two"]["percentile_time_spent_by_subtopic"] = InlineImage(doc, f"{users_images_dir}/percentile_time_spent_by_subtopic.png", width=Mm(image_size))

    # Section Three
    context["section_three"]["weakest_topics"] = section_three_data["competencies"]
    context["section_three"]["weakest_metric"] = section_three_data["skills"]["name"]
    context["section_three"]["studying_techniques"] = section_three_data["skills"]["methods"]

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

# if __name__ == "__main__":
#     data = fetch_data()
#     if data:
#         generate_docx(data)
#         convert_to_pdf()
#         print("PDF generated successfully!")
#     else:
#         print("No user data found.")
