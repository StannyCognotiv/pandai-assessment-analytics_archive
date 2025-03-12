import os
import subprocess
import pdfkit
from docxtpl import DocxTemplate, InlineImage
from docx.shared import Mm
from dotenv import load_dotenv
from app.database.models import session, User

load_dotenv()

OUTPUT_DOC = "output.docx"
OUTPUT_PDF = 'output.pdf'
IMAGE_PATH = os.path.abspath("img.jpg")


def fetch_data():
    """Fetch data using SQLAlchemy"""
    user = session.query(User).first()
    if user:
        return {"name": user.name, "date": user.date.strftime("%Y-%m-%d"), "description": user.description}
    return None

def generate_docx(context):
    """Generate a Word document"""
    doc = DocxTemplate("test_template.docx")
    context["my_image"] = InlineImage(doc, IMAGE_PATH, width=Mm(100))
    doc.render(context)
    doc.save(OUTPUT_DOC)

def convert_to_pdf():
    """Convert DOCX to PDF using LibreOffice (`soffice`) in headless mode"""
    input_path = OUTPUT_DOC
    output_dir = "."
    
    try:
        subprocess.run(
            ['soffice', '--headless', '--convert-to', 'pdf', '--outdir', output_dir, input_path],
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
