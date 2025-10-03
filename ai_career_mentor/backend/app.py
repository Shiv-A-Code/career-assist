from flask import Flask, request, jsonify
from flask_cors import CORS
import nltk
import PyPDF2
import docx
import json
import os
# import openai  # Commented out for static response
from nltk.tokenize import RegexpTokenizer
from dotenv import load_dotenv
load_dotenv()

# openai.api_key = os.getenv("OPENAI_API_KEY")  # Commented out
# print(os.getenv("OPENAI_API_KEY"))  # Optional debug print

app = Flask(__name__)
CORS(app)

def ensure_nltk_resources():
    try:
        nltk.data.find('corpora/stopwords')
    except LookupError:
        nltk.download('stopwords')

ensure_nltk_resources()

@app.route('/')
def index():
    return "Backend is running!"

def extract_resume_text(resume):
    resume_text = ""
    try:
        if resume.filename.endswith('.pdf'):
            reader = PyPDF2.PdfReader(resume)
            for page in reader.pages:
                text = page.extract_text()
                if text:
                    resume_text += text + "\n"
        elif resume.filename.endswith('.docx'):
            doc = docx.Document(resume)
            for para in doc.paragraphs:
                resume_text += para.text + "\n"
    except Exception as e:
        print("Resume parsing error:", e)
        resume_text = "Could not read resume file."
    return resume_text

def generate_ai_recommendations(text_blob):
    # Commented out AI logic
    """
    prompt = f'''
    Based on the following user profile, suggest:
    - 3 suitable job roles
    - 2 higher study options
    - A 3-step career roadmap
    - Learning paths with resources for key skills

    Profile:
    {text_blob}

    Respond in JSON format with keys: job_roles, higher_studies, roadmap, learning_paths.
    '''

    response = openai.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    reply = response.choices[0].message.content
    try:
        return json.loads(reply)
    except Exception as e:
        print("AI response parsing error:", e)
        return {
            "job_roles": ["Could not parse AI response"],
            "higher_studies": [],
            "roadmap": [],
            "learning_paths": {}
        }
    """

    # Static fallback response
    return {
        "job_roles": ["AI Engineer", "Web Developer", "Data Analyst"],
        "higher_studies": ["M.Tech in Artificial Intelligence", "MBA in Tech Management"],
        "roadmap": [
            "Step 1: Master Python and Flask",
            "Step 2: Build real-world projects",
            "Step 3: Apply for internships"
        ],
        "learning_paths": {
            "Python": "https://realpython.com",
            "AI": "https://www.coursera.org/learn/machine-learning",
            "Web Development": "https://developer.mozilla.org/en-US/"
        }
    }

@app.route('/recommendations', methods=['POST'])
def get_recommendations():
    try:
        skills = request.form.get('skills')
        interests = request.form.get('interests')
        projects = request.form.get('projects')
        resume = request.files.get('resume')

        if not skills or not interests or not projects:
            return jsonify({"error": "Missing required fields"}), 400

        tokenizer = RegexpTokenizer(r'\w+')
        skills_tokens = tokenizer.tokenize(skills.lower())
        interests_tokens = tokenizer.tokenize(interests.lower())
        projects_tokens = tokenizer.tokenize(projects.lower())

        all_text = " ".join(skills_tokens + interests_tokens + projects_tokens)

        if resume and resume.filename:
            resume_text = extract_resume_text(resume)
            all_text += " " + resume_text

        recommendations = generate_ai_recommendations(all_text)

        return jsonify({
            "status": "recommendations generated",
            "recommendations": recommendations
        })

    except Exception as e:
        print("Error:", e)
        return jsonify({"error": "Internal server error", "details": str(e)}), 500

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
