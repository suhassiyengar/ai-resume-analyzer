from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import re
import PyPDF2
import os
import pandas as pd
import numpy as np

app = Flask(__name__)
CORS(app)

MODEL_PATH = 'model.pkl'
VECTORIZER_PATH = 'vectorizer.pkl'
ENCODER_PATH = 'encoder.pkl'
CSV_PATH = os.path.join('data', 'kaggle', 'Resume.csv')

ROLE_SKILLS_DB = {
    "Data Science": {
        "Python": 10, "Machine Learning": 10, "SQL": 6, "Pandas": 5, "NumPy": 5,
        "Scikit-learn": 5, "TensorFlow": 5, "Keras": 5, "Deep Learning": 6, "NLP": 5,
        "Statistics": 4, "Tableau": 3, "Power BI": 3, "Big Data": 3, "Spark": 3,
        "Hadoop": 2, "Matplotlib": 2, "Seaborn": 2, "Excel": 1
    },
    "Web Designing": {
        "HTML": 8, "CSS": 8, "JavaScript": 10, "React": 10, "Responsive Design": 6,"MongoDB": 5,
        "Express.js": 8,
        "UI/UX": 5, "Figma": 5, "Photoshop": 4, "Bootstrap": 4, "Adobe XD": 4,
        "Tailwind": 3, "SASS": 3, "jQuery": 3, "Git": 2, "Wireframing": 2, "Node.js": 8
    },
    "Java Developer": {
        "Java": 10, "Spring": 8, "Spring Boot": 9, "Hibernate": 6, "SQL": 6,
        "Microservices": 7, "REST API": 6, "J2EE": 5, "Maven": 4, "Git": 3,
        "Jenkins": 3, "Docker": 3, "Kubernetes": 3, "JUnit": 2, "Kafka": 2
    },
    "Python Developer": {
        "Python": 10, "Django": 9, "Flask": 8, "SQL": 6, "REST API": 6,
        "Git": 4, "Pandas": 3, "Docker": 4, "AWS": 4, "Linux": 3,
        "Redis": 3, "Celery": 3, "NumPy": 2, "React": 2, "FastAPI": 5
    },
    "DevOps Engineer": {
        "AWS": 10, "Docker": 10, "Kubernetes": 10, "Jenkins": 8, "Linux": 8,
        "CI/CD": 9, "Terraform": 7, "Ansible": 6, "Git": 5, "Bash": 5,
        "Azure": 6, "GCP": 5, "Nagios": 3, "Prometheus": 3, "Grafana": 3
    },
    "Software Engineer": {
        "Java": 8, "Python": 8, "C++": 9, "C": 8, "JavaScript": 8, "Data Structures": 8,
        "Algorithms": 8, "SQL": 6, "System Design": 6, "Git": 5, "OOP": 5,
        "VS Code": 2, "Linux": 3, "Debugging": 4, "React": 4, "Node.js": 4, "Computer Science": 5
    },
    "General": {
        "Communication": 5, "Problem Solving": 5, "Teamwork": 4, "Git": 4,
        "Office": 3, "Excel": 3, "Time Management": 3
    }
}

SKILL_ALIASES = {
    "javascript": ["java script", "js", "es6"],
    "react": ["reactjs", "react.js", "react js"],
    "node.js": ["nodejs", "node js", "node"],
    "machine learning": ["ml", "machine-learning"],
    "artificial intelligence": ["ai", "aiml"],
    "ui/ux": ["ui", "ux", "user interface", "user experience"],
    "c++": ["cpp", "c plus plus"],
    "dotnet": [".net", "dot net"],
    "qa": ["quality assurance", "testing"],
    "aws": ["amazon web services"],
    "html": ["html5"],
    "css": ["css3"]
}

ROLE_ALIASES = {
    "Software Engineer": ["Java Developer", "Python Developer", "DotNet Developer", "DevOps Engineer", "Web Designing"],
    "Web Developer": ["Web Designing", "Java Developer", "Python Developer", "DotNet Developer"],
    "Data Scientist": ["Data Science", "Data Analyst", "Machine Learning Engineer"],
}

try:
    model = pickle.load(open(MODEL_PATH, 'rb'))
    vectorizer = pickle.load(open(VECTORIZER_PATH, 'rb'))
    encoder = pickle.load(open(ENCODER_PATH, 'rb'))
except FileNotFoundError:
    model, vectorizer, encoder = None, None, None

def clean_resume(resume_text):
    resume_text = re.sub(r'http\S+\s*', ' ', resume_text)
    resume_text = re.sub(r'RT|cc', ' ', resume_text)
    resume_text = re.sub(r'#\S+', '', resume_text)
    resume_text = re.sub(r'@\S+', '  ', resume_text)
    resume_text = re.sub(r'[%s]' % re.escape(r"""!"#$%&'()*+,-./:;<=>?@[\]^_`{|}~"""), ' ', resume_text)
    resume_text = re.sub(r'[^\x00-\x7f]', r' ', resume_text)
    resume_text = re.sub(r'\s+', ' ', resume_text)
    return resume_text

def normalize_text(text):
    text = text.lower()
    for standard, variations in SKILL_ALIASES.items():
        for var in variations:
            pattern = r'\b' + re.escape(var) + r'\b'
            text = re.sub(pattern, standard, text)
    return text

def extract_skills_weighted(resume_text, target_role):
    normalized_text = normalize_text(resume_text)
    
    role_skills = ROLE_SKILLS_DB.get(target_role, {})
    if not role_skills:
        if target_role in ROLE_ALIASES:
            primary_alias = ROLE_ALIASES[target_role][0]
            role_skills = ROLE_SKILLS_DB.get(primary_alias, ROLE_SKILLS_DB["General"])
        else:
            role_skills = ROLE_SKILLS_DB["General"]

    missing = []
    present = []
    current_score = 0
    total_possible = 0

    for skill, weight in role_skills.items():
        total_possible += weight
        normalized_skill = normalize_text(skill)
        pattern = r'\b' + re.escape(normalized_skill) + r'\b'
        if re.search(pattern, normalized_text):
            present.append(skill)
            current_score += weight
        else:
            missing.append(skill)
            
    skill_percentage = 0
    if total_possible > 0:
        skill_percentage = (current_score / total_possible) * 100

    return missing, present, skill_percentage

def correct_prediction_logic(text, original_prediction):
    """
    Heuristic: If model predicts 'Business Development' (or non-tech) 
    but we see specific technical keywords, we OVERRIDE the model.
    """
    text = text.lower()
    
    # Heuristic scoring buckets
    scores = {
        "Software Engineer": 0,
        "Data Science": 0,
        "Web Designing": 0,
        "DevOps Engineer": 0
    }
    
    # Strong signals
    keywords = {
        "Software Engineer": ["C++", "C", "java", "algorithms", "data structures", "system design"],
        "Data Science": ["machine learning", "neural network", "deep learning", "nlp", "tensorflow", "pytorch", "pandas"],
        "Web Designing": ["react", "javascript", "html", "css", "node", "frontend", "backend", "mern"],
        "DevOps Engineer": ["docker", "kubernetes", "aws", "jenkins", "pipeline"]
    }
    
    # Count hits
    for role, keys in keywords.items():
        for k in keys:
            if k in text:
                scores[role] += 1
                
    best_role = max(scores, key=scores.get)
    max_hits = scores[best_role]
    
    # If original prediction is non-technical, but we have strong technical hits
    non_tech_roles = ["Business Development", "Sales", "HR", "Arts", "Advocate", "Health and fitness", "PMO", "Operations Manager"]
    
    if original_prediction in non_tech_roles and max_hits >= 2:
        return best_role # Override!
    
    # Special Case: If "Python" is dominant but labeled "Software Engineer", maybe "Python Developer"?
    # For now, let's stick to the main override.
    
    return original_prediction

@app.route('/roles', methods=['GET'])
def get_roles():
    raw_roles = []
    if encoder is not None:
        raw_roles = encoder.classes_.tolist()
    elif os.path.exists(CSV_PATH):
        try:
            df = pd.read_csv(CSV_PATH)
            col = 'Category' if 'Category' in df.columns else 'label'
            if col in df.columns:
                raw_roles = df[col].unique().tolist()
        except:
            pass
            
    all_roles = set(raw_roles)
    all_roles.update(ROLE_ALIASES.keys())
    return jsonify({'roles': sorted(list(all_roles))})

@app.route('/analyze', methods=['POST'])
def analyze_resume():
    if not model:
        return jsonify({"error": "Model not loaded"}), 500

    if 'resume' not in request.files or 'role' not in request.form:
        return jsonify({"error": "Missing data"}), 400
    
    file = request.files['resume']
    target_role = request.form['role']
    
    try:
        reader = PyPDF2.PdfReader(file)
        text = ""
        for page in reader.pages:
            extract = page.extract_text()
            if extract:
                text += extract + " "
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    cleaned_text = clean_resume(text)
    input_features = vectorizer.transform([cleaned_text])
    
    # 1. ML Prediction
    prediction_id = model.predict(input_features)[0]
    raw_predicted_role = encoder.inverse_transform([prediction_id])[0]
    
    probabilities = model.predict_proba(input_features)[0]
    model_confidence = probabilities[prediction_id]
    
    # 2. Heuristic Correction (The Fix for 'Business Development')
    final_predicted_role = correct_prediction_logic(cleaned_text, raw_predicted_role)
    
    # If we overrode the model, we should trust our override more than the model's confidence
    if final_predicted_role != raw_predicted_role:
        model_confidence = 0.95 # High confidence in our keyword check

    # 3. Skill Extraction
    missing_skills, present_skills, skill_match_pct = extract_skills_weighted(text, target_role)
    
    # 4. Final Scoring
    is_role_match = False
    if final_predicted_role.lower() == target_role.lower():
        is_role_match = True
    elif target_role in ROLE_ALIASES and final_predicted_role in ROLE_ALIASES[target_role]:
        is_role_match = True
        
    final_score = (model_confidence * 100 * 0.4) + (skill_match_pct * 0.6)
    
    if not is_role_match:
        final_score -= 15
        
    final_score = min(99, max(5, final_score))
    
    role_map = ROLE_SKILLS_DB.get(target_role, ROLE_SKILLS_DB["General"])
    missing_skills.sort(key=lambda x: role_map.get(x, 1), reverse=True)

    return jsonify({
        "predicted_role": final_predicted_role,
        "match_percentage": round(final_score),
        "model_confidence": float(model_confidence),
        "missing_skills": missing_skills[:5], 
        "present_skills": present_skills
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)