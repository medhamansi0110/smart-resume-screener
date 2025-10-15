import os
import json
from flask import Flask, request, jsonify, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import fitz  # PyMuPDF
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# --- Configuration ---
# Your GOOGLE_API_KEY should be in a .env file in this same directory
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'uploads')
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# --- App & Database Setup ---
app = Flask(__name__, static_folder='../frontend', static_url_path='/')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///candidates.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
db = SQLAlchemy(app)

# --- Database Model ---
class Candidate(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(100), nullable=False)
    score = db.Column(db.Integer, nullable=False)
    justification = db.Column(db.Text, nullable=False)
    extracted_skills = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'score': self.score,
            'justification': self.justification,
            'skills': self.extracted_skills.split(',') if self.extracted_skills else []
        }

# --- Helper Function: Extract Text from PDF ---
def extract_text_from_pdf(file_path):
    try:
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return None

# --- Helper Function: Call LLM for Analysis ---
def get_llm_analysis(resume_text, job_description):
    generation_config = {
      "temperature": 0.4,
      "top_p": 1,
      "top_k": 1,
      "max_output_tokens": 2048,
    }
    # VVV THIS IS THE ONLY LINE THAT CHANGED VVV
    model = genai.GenerativeModel(model_name="gemini-pro-latest",
                                  generation_config=generation_config)
    
    prompt = f"""
    You are an expert HR recruitment specialist. Your task is to analyze the resume and job description provided.
    Your entire response must be a single, valid JSON object and nothing else. Do not include markdown formatting like ```json or any introductory text.

    **Resume Text:**
    {resume_text}

    **Job Description:**
    {job_description}

    **Instructions:**
    1.  Compare the resume against the job description.
    2.  Calculate a "match_score" on a scale of 1 to 10.
    3.  Provide a concise "justification" for the score.
    4.  Extract a list of the top 5 most relevant "skills" from the resume.

    **JSON Output Format:**
    {{
      "match_score": <integer>,
      "justification": "<string>",
      "skills": ["<skill1>", "<skill2>", ...]
    }}
    """
    
    try:
        response = model.generate_content(prompt)
        cleaned_text = response.text.strip().replace("```json", "").replace("```", "").strip()
        result = json.loads(cleaned_text)
        return result
    except Exception as e:
        print(f"Error calling Google LLM or parsing JSON: {e}")
        print(f"Raw LLM Response: {response.text if 'response' in locals() else 'No response'}")
        return None

# --- API Endpoints ---
@app.route('/')
def index():
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/screen', methods=['POST'])
def screen_resume():
    if 'resume' not in request.files or 'job_description' not in request.form:
        return jsonify({'error': 'Missing resume file or job description'}), 400

    resume_file = request.files['resume']
    job_description = request.form['job_description']
    
    if resume_file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], resume_file.filename)
    resume_file.save(filepath)

    resume_text = extract_text_from_pdf(filepath)
    if not resume_text:
        return jsonify({'error': 'Could not extract text from PDF'}), 500

    analysis = get_llm_analysis(resume_text, job_description)
    if not analysis:
        return jsonify({'error': 'Failed to get analysis from LLM'}), 500

    try:
        new_candidate = Candidate(
            filename=resume_file.filename,
            score=int(analysis.get('match_score', 0)),
            justification=analysis.get('justification', 'No justification provided.'),
            extracted_skills=','.join(analysis.get('skills', []))
        )
        db.session.add(new_candidate)
        db.session.commit()
    except Exception as e:
        return jsonify({'error': f'Database error: {e}'}), 500

    return jsonify({'message': 'Resume screened successfully!', 'data': analysis}), 201


@app.route('/results', methods=['GET'])
def get_results():
    candidates = Candidate.query.order_by(Candidate.score.desc()).all()
    return jsonify([c.to_dict() for c in candidates])

# --- Main Execution ---
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5001)