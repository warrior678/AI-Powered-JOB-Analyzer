import streamlit as st
from pypdf import PdfReader
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import io

# -------------------------------
# Page Configuration
# -------------------------------
st.set_page_config(page_title="AI Job Analyzer", layout="wide")
st.title("🤖 AI Powered Job Analyzer")

# -------------------------------
# Role Selection
# -------------------------------
role = st.selectbox(
    "Select Target Role",
    ["Data Analyst", "Business Analyst", "AI / ML Analyst"]
)

# -------------------------------
# Inputs
# -------------------------------
resume = st.file_uploader("Upload your Resume (PDF)", type=["pdf"])
job_description = st.text_area("Paste Job Description here")

# -------------------------------
# Role-Based Skill Maps
# -------------------------------
ROLE_SKILLS = {
    "Data Analyst": {
        "python": 1.0, "sql": 1.0, "excel": 0.9,
        "power bi": 0.8, "tableau": 0.8,
        "statistics": 0.7, "communication": 0.6
    },
    "Business Analyst": {
        "excel": 1.0, "sql": 0.9, "communication": 1.0,
        "data analysis": 0.8, "power bi": 0.7
    },
    "AI / ML Analyst": {
        "python": 1.0, "machine learning": 1.0,
        "statistics": 0.9, "numpy": 0.8,
        "pandas": 0.8, "sql": 0.6
    }
}

# -------------------------------
# Learning Recommendations
# -------------------------------
LEARNING_MAP = {
    "python": "Practice Python, Pandas, NumPy with projects",
    "sql": "Advanced joins, subqueries, optimization",
    "excel": "Pivot tables, dashboards, business models",
    "power bi": "DAX, interactive dashboards",
    "tableau": "Storytelling dashboards",
    "statistics": "Probability, hypothesis testing",
    "machine learning": "Regression, classification projects",
    "numpy": "Numerical computing optimization",
    "pandas": "EDA and real datasets",
    "communication": "Present insights clearly",
    "data analysis": "EDA to business insights"
}

# -------------------------------
# Helper Functions
# -------------------------------
def extract_text_from_pdf(pdf_file):
    reader = PdfReader(pdf_file)
    text = ""
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text += extracted
    return text.lower()

def extract_skills(text, skills):
    return {skill for skill in skills if skill in text}

def analyze_resume(resume_text, jd_text, role):
    role_skills = ROLE_SKILLS[role]

    resume_skills = extract_skills(resume_text, role_skills.keys())
    jd_skills = extract_skills(jd_text.lower(), role_skills.keys())

    matched = resume_skills.intersection(jd_skills)
    missing = jd_skills - resume_skills

    total_weight = sum(role_skills.values())
    matched_weight = sum(role_skills[s] for s in matched)

    skill_match = int((matched_weight / total_weight) * 100)
    ats_score = int(skill_match * 0.7 + min(len(resume_text.split()) / 800 * 30, 30))

    return skill_match, ats_score, matched, missing

def generate_pdf(role, skill_match, ats_score, matched, missing):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(50, y, "ATS Resume Evaluation Report")

    y -= 40
    pdf.setFont("Helvetica", 12)
    pdf.drawString(50, y, f"Target Role: {role}")

    y -= 30
    pdf.drawString(50, y, f"Skill Match Percentage: {skill_match}%")
    y -= 20
    pdf.drawString(50, y, f"ATS Score: {ats_score}/100")

    y -= 30
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Matched Skills:")
    pdf.setFont("Helvetica", 11)

    y -= 20
    for skill in matched:
        pdf.drawString(70, y, f"- {skill}")
        y -= 15

    y -= 10
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Missing Skills:")
    pdf.setFont("Helvetica", 11)

    y -= 20
    for skill in missing:
        pdf.drawString(70, y, f"- {skill}")
        y -= 15

    y -= 20
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(50, y, "Learning Recommendations:")

    y -= 20
    pdf.setFont("Helvetica", 11)
    for skill in missing:
        rec = LEARNING_MAP.get(skill, "Learn fundamentals and practice")
        pdf.drawString(70, y, f"- {skill}: {rec}")
        y -= 15

    y -= 30
    pdf.setFont("Helvetica-Bold", 12)
    if ats_score >= 75:
        pdf.drawString(50, y, "Final Recommendation: High Hiring Potential")
    elif ats_score >= 50:
        pdf.drawString(50, y, "Final Recommendation: Moderate Hiring Potential")
    else:
        pdf.drawString(50, y, "Final Recommendation: Low Hiring Potential")

    pdf.showPage()
    pdf.save()
    buffer.seek(0)
    return buffer

# -------------------------------
# Main Logic
# -------------------------------
if st.button("Analyze"):
    if resume and job_description:
        resume_text = extract_text_from_pdf(resume)
        skill_match, ats_score, matched, missing = analyze_resume(
            resume_text, job_description, role
        )

        st.subheader("📊 Analysis Result")
        st.metric("Skill Match %", f"{skill_match}%")
        st.metric("ATS Score", f"{ats_score}/100")

        st.success("Analysis completed successfully 🚀")

        pdf_file = generate_pdf(role, skill_match, ats_score, matched, missing)

        st.download_button(
            label="📄 Download ATS Report (PDF)",
            data=pdf_file,
            file_name="ATS_Resume_Report.pdf",
            mime="application/pdf"
        )

    else:
        st.warning("Please upload resume and paste job description.")
