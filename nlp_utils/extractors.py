import spacy
import re
import streamlit as st

_nlp_model = None

def load_spacy_model():
    global _nlp_model
    if _nlp_model is None:
        try:
            _nlp_model = spacy.load("en_core_web_sm")
        except OSError:
            st.error("SpaCy model 'en_core_web_sm' not found. Please run: `python -m spacy download en_core_web_sm`")
            st.stop()
    return _nlp_model

def extract_contact_info(text: str) -> dict:
    """Extracts email and phone numbers using regex."""
    emails = re.findall(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", text)
    # A more robust phone number regex might be needed for international formats
    phone_numbers = re.findall(r"(\+\d{1,3}\s?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}(?:\s*x\s*\d+)?", text)
    return {"emails": list(set(emails)), "phone_numbers": list(set(phone_numbers))}

def extract_name_spacy(text: str) -> str:
    """Extracts a potential name using SpaCy's NER."""
    nlp = load_spacy_model()
    doc = nlp(text)
    # Prioritize the first PERSON entity found, which is often the name
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return "Not found"

# This function becomes less critical for "any kind of info" but useful for structured skill lists
def extract_skills_spacy(text: str) -> list[str]:
    """
    Extracts potential skills by searching for common tech skills.
    For more robust skill extraction, consider a custom SpaCy EntityRuler or
    a pre-defined vocabulary of skills.
    """
    nlp = load_spacy_model()
    doc = nlp(text.lower())
    
    # This list should be extensive and tailored to the types of resumes you expect.
    common_tech_skills = [
        "python", "java", "c++", "c#", "javascript", "typescript", "html", "css", "react", "angular", "vue.js",
        "node.js", "express.js", "django", "flask", "ruby on rails", "php", "laravel", "go", "swift", "kotlin",
        "sql", "mysql", "postgresql", "mongodb", "redis", "firebase", "aws", "azure", "google cloud platform",
        "docker", "kubernetes", "jenkins", "git", "github", "gitlab", "jira", "confluence", "scrum", "agile",
        "machine learning", "deep learning", "nlp", "computer vision", "tensorflow", "pytorch", "keras", "scikit-learn",
        "pandas", "numpy", "matplotlib", "seaborn", "r", "sas", "tableau", "power bi", "excel", "spark", "hadoop",
        "linux", "unix", "windows server", "bash", "shell scripting", "cybersecurity", "networking", "api development",
        "restful apis", "graphql", "microservices", "frontend", "backend", "full-stack", "ui/ux design", "figma",
        "adobe xd", "photoshop", "illustrator", "autocad", "solidworks", "project management", "data analysis",
        "data science", "etl", "data warehousing", "cloud computing", "virtualization", "devops", "sre", "blockchain",
        "unity", "unreal engine", "game development", "mobile development", "android", "ios", "qa", "testing",
        "selenium", "cypress", "jmeter", "pytest", "unittest", "robotics", "iot", "big data", "natural language processing"
    ]
    
    found_skills = [skill for skill in common_tech_skills if skill in doc.text]
    return list(set(found_skills))