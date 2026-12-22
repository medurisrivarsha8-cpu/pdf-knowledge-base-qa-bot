from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from pypdf import PdfReader
ROOT=Path(__file__).parent; OUT=ROOT/"outputs"; OUT.mkdir(exist_ok=True); target=ROOT/"approved_sample_handbook.pdf"; s=getSampleStyleSheet()
story=[Paragraph("Fictional Student Handbook",s["Title"]),Spacer(1,12),Paragraph("Page 1 — Attendance and Leave",s["Heading2"]),Paragraph("Students are expected to attend all scheduled classes. Attendance is recorded by the course instructor.",s["BodyText"]),Spacer(1,8),Paragraph("A student requesting planned leave must submit the request to the class mentor at least two working days before the leave date.",s["BodyText"]),PageBreak(),Paragraph("Page 2 — Unexpected and Medical Leave",s["Heading2"]),Paragraph("If an unexpected situation prevents advance notice, the student must contact the class mentor as soon as reasonably possible.",s["BodyText"]),Spacer(1,8),Paragraph("Medical documentation may be attached to support a medical leave request. The class mentor reviews each request and communicates the decision to the student.",s["BodyText"])]
SimpleDocTemplate(str(target),pagesize=A4).build(story); reader=PdfReader(str(target)); pages=[]
for i,page in enumerate(reader.pages[:2],1): pages.append(f"--- PAGE {i} ---\\n{page.extract_text() or ''}")
(OUT/"extracted_text.txt").write_text("\\n\\n".join(pages),encoding="utf-8")
(OUT/"pdf_visual_check.txt").write_text("Open the PDF and extracted_text.txt side by side. Check headings, paragraph order, punctuation and missing words.\\nMissing/malformed content observed: ____________________\\nReviewer/date: ____________________\\n",encoding="utf-8")
print("PDF pages:",len(reader.pages)); print("Extracted two pages to outputs/extracted_text.txt")
