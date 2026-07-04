import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import google.generativeai as genai
import PyPDF2

# Load variables from the .env file (this is where your API key lives)
load_dotenv()

app = Flask(__name__)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Did you create a .env file with your key in it?"
    )

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel("gemini-2.5-flash")


def extract_text_from_pdf(file_stream):
    """Read a PDF file and return all its text as a single string."""
    reader = PyPDF2.PdfReader(file_stream)
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    resume_text = ""

    # Case 1: user uploaded a PDF file
    if "resume_file" in request.files and request.files["resume_file"].filename != "":
        file = request.files["resume_file"]
        if file.filename.lower().endswith(".pdf"):
            resume_text = extract_text_from_pdf(file)
        else:
            return jsonify({"error": "Please upload a PDF file."}), 400
    # Case 2: user pasted their resume text instead
    else:
        resume_text = request.form.get("resume_text", "").strip()

    job_description = request.form.get("job_description", "").strip()

    if not resume_text:
        return jsonify(
            {"error": "No resume text found. Please paste text or upload a PDF."}
        ), 400

    prompt = f"""
You are an expert resume reviewer and career coach.

Analyze the following resume{" against the job description provided" if job_description else ""}.

RESUME:
{resume_text}

{"JOB DESCRIPTION:" + chr(10) + job_description if job_description else ""}

Provide your analysis in the following format, using plain text with clear headings
(no markdown symbols like # or *):

MATCH SCORE: (a number out of 100 for how well the resume fits the job description;
if no job description was given, give an overall resume quality score out of 100)

STRENGTHS:
(list 3-5 strengths as short bullet points, one per line, starting with a dash)

WEAKNESSES:
(list 3-5 weaknesses or gaps as short bullet points, one per line, starting with a dash)

SUGGESTIONS:
(list 3-5 concrete, actionable suggestions to improve the resume, one per line, starting with a dash)

MISSING KEYWORDS:
(if a job description was provided, list important keywords/skills missing from the
resume, comma separated. If no job description was given, write "N/A")
"""

    try:
        response = model.generate_content(prompt)
        analysis_text = response.text
    except Exception as e:
        return jsonify({"error": f"Gemini API error: {str(e)}"}), 500

    return jsonify({"analysis": analysis_text})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
