from flask import Flask, render_template, request
import pdfplumber
import re

app = Flask(__name__)

def extract_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            if page.extract_text():
                text += page.extract_text()
    return text.lower()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    file = request.files['resume']
    job_desc = request.form.get("job_desc")

    if file:
        text = extract_text(file)

        skills = [
            "python", "machine learning", "deep learning", "nlp",
            "data analysis", "pandas", "numpy", "tensorflow",
            "flask", "django", "sql", "mongodb",
            "html", "css", "javascript", "react"
        ]

        found_skills = []
        missing_skills = []
        skill_count = {}

        for skill in skills:
            if skill in text:
                found_skills.append(skill)
                skill_count[skill] = text.count(skill)
            else:
                missing_skills.append(skill)

        resume_score = int((len(found_skills) / len(skills)) * 100)

    
        match_score = 0
        if job_desc:
            job_desc = job_desc.lower()
            job_words = set(re.findall(r'\b\w+\b', job_desc))
            resume_words = set(re.findall(r'\b\w+\b', text))

            if len(job_words) > 0:
                match_score = int(len(job_words & resume_words) / len(job_words) * 100)

        if resume_score < 40:
            feedback = "⚠️ Your resume needs improvement. Add more relevant skills."
        elif resume_score < 70:
            feedback = "👍 Good resume, but you can improve by adding more technical skills."
        else:
            feedback = "🔥 Excellent resume! You match most job requirements."

        return render_template(
            'result.html',
            skills=found_skills,
            missing_skills=missing_skills,
            resume_score=resume_score,
            match_score=match_score,
            skill_count=skill_count,
            feedback=feedback
        )

    return "No file uploaded"

if __name__ == '__main__':
    app.run(debug=True)