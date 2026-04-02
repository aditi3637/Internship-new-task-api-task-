"""
Resume Parser API
A clean, working API that accepts .docx resumes, extracts text, generates metadata,
stores it in JSON format, and returns responses via API.
"""

from flask import Flask, request, jsonify
from docx import Document
import json
import os
import re
import uuid
import logging
from datetime import datetime
from typing import Dict, List, Optional

# Initialize Flask app
app = Flask(__name__)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configure maximum file size (5MB)
app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

# Create directories for storage
UPLOAD_DIR = "uploads"
DATA_DIR = "data"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)


def extract_text_from_docx(file_path: str) -> str:
    """
    Extract text from a .docx file.
    
    Args:
        file_path: Path to the .docx file
        
    Returns:
        Extracted text as a string
    """
    try:
        doc = Document(file_path)
        full_text = []
        
        # Extract text from paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                full_text.append(paragraph.text)
        
        # Extract text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        full_text.append(cell.text)
        
        return '\n'.join(full_text)
    except Exception as e:
        raise Exception(f"Error extracting text from document: {str(e)}")


def extract_skills(text: str) -> List[str]:
    """
    Extract skills from resume text using pattern matching.
    
    Args:
        text: Resume text
        
    Returns:
        List of identified skills
    """
    # Normalize text to lowercase for better matching
    text_lower = text.lower()
    
    # Common technical skills keywords
    skill_patterns = [
        # Programming Languages
        r'\b(Python|Java|JavaScript|TypeScript|C\+\+|C#|Ruby|Go|Rust|Swift|Kotlin|PHP|Scala|R|MATLAB)\b',
        # Web Technologies
        r'\b(HTML|CSS|React|Angular|Vue\.js|Node\.js|Express|Django|Flask|FastAPI|Spring|ASP\.NET)\b',
        # Databases
        r'\b(SQL|MySQL|PostgreSQL|MongoDB|Redis|Oracle|SQLite|Cassandra|DynamoDB|Firebase)\b',
        # Cloud & DevOps
        r'\b(AWS|Azure|GCP|Docker|Kubernetes|Jenkins|Git|CI/CD|Terraform|Ansible|Linux|Unix)\b',
        # Data Science & ML
        r'\b(Machine Learning|Deep Learning|TensorFlow|PyTorch|Pandas|NumPy|Scikit-learn|NLP|Computer Vision)\b',
        # Soft Skills
        r'\b(Leadership|Communication|Teamwork|Problem-solving|Analytical|Project Management|Agile|Scrum)\b',
        # Other Tools
        r'\b(Microsoft Office|Excel|PowerPoint|Word|JIRA|Confluence|Slack|Tableau|Power BI)\b'
    ]
    
    skills = set()
    
    for pattern in skill_patterns:
        matches = re.findall(pattern, text_lower, re.IGNORECASE)
        for match in matches:
            skills.add(match.strip())
    
    return sorted(list(skills))


def extract_education(text: str) -> List[Dict[str, str]]:
    """
    Extract education information from resume text.
    
    Args:
        text: Resume text
        
    Returns:
        List of education entries
    """
    education = []
    
    # Common degree patterns
    degree_patterns = [
        r'(Bachelor|B\.?S\.?|B\.?A\.?|B\.?E\.?|B\.?Tech|B\.?Sc|Undergraduate)\s*(?:of|in|,)?\s*([^\n,]+)',
        r'(Master|M\.?S\.?|M\.?A\.?|M\.?E\.?|M\.?Tech|M\.?Sc|Graduate)\s*(?:of|in|,)?\s*([^\n,]+)',
        r'(PhD|Ph\.?D\.?|Doctorate|Doctoral)\s*(?:of|in|,)?\s*([^\n,]+)',
        r'(MBA|M\.?B\.?A\.?)\s*(?:in|,)?\s*([^\n,]+)',
        r'(Associate|Diploma|Certificate)\s*(?:of|in|,)?\s*([^\n,]+)'
    ]
    
    # University/College patterns
    university_pattern = r'(University|College|Institute|School)\s+of\s+([^\n,]+)'
    
    # Year pattern
    year_pattern = r'(19|20)\d{2}'
    
    lines = text.split('\n')
    
    for i, line in enumerate(lines):
        line_lower = line.lower()
        
        # Check for education section
        if any(keyword in line_lower for keyword in ['education', 'academic', 'qualification', 'degree']):
            # Look ahead for education details
            for j in range(i+1, min(i+10, len(lines))):
                next_line = lines[j]
                
                # Check for degree
                for pattern in degree_patterns:
                    match = re.search(pattern, next_line, re.IGNORECASE)
                    if match:
                        degree = match.group(0).strip()
                        
                        # Look for university in same or nearby lines
                        university = ""
                        for k in range(max(0, j-2), min(len(lines), j+3)):
                            uni_match = re.search(university_pattern, lines[k], re.IGNORECASE)
                            if uni_match:
                                university = uni_match.group(0).strip()
                                break
                        
                        # Look for year
                        year = ""
                        year_match = re.search(year_pattern, next_line)
                        if year_match:
                            year = year_match.group(0)
                        
                        education.append({
                            "degree": degree,
                            "university": university,
                            "year": year
                        })
                        break
    
    # If no education found in structured format, try to find any degree mentions
    if not education:
        for pattern in degree_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                if isinstance(match, tuple):
                    degree = f"{match[0]} {match[1]}".strip()
                else:
                    degree = match.strip()
                education.append({
                    "degree": degree,
                    "university": "",
                    "year": ""
                })
    
    return education


def extract_experience(text: str) -> List[Dict[str, str]]:
    """
    Extract work experience information from resume text.
    
    Args:
        text: Resume text
        
    Returns:
        List of experience entries
    """
    experience = []
    
    # Job title patterns
    job_titles = [
        r'(Software Engineer|Developer|Programmer|Architect|Analyst|Consultant|Manager|Director|Lead|Senior|Junior|Intern)',
        r'(Data Scientist|Data Analyst|Machine Learning Engineer|AI Engineer)',
        r'(Product Manager|Project Manager|Scrum Master|Team Lead)',
        r'(Designer|UX|UI|Graphic Designer)',
        r'(DevOps|SRE|System Administrator|Network Engineer)',
        r'(Marketing|Sales|Business Development|Account Manager)',
        r'(HR|Human Resources|Recruiter|Talent Acquisition)'
    ]
    
    # Company indicators
    company_indicators = [
        r'(Inc\.|LLC|Ltd\.|Corp\.|Corporation|Company|Co\.|Group|Technologies|Solutions|Systems)',
        r'(at|@)\s+([A-Z][A-Za-z\s&]+)'
    ]
    
    # Date patterns
    date_pattern = r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*\d{4})\s*[-–to]+\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*\d{4}|Present|Current|Now)'
    
    lines = text.split('\n')
    
    for i, line in enumerate(lines):
        line_lower = line.lower()
        
        # Check for experience section
        if any(keyword in line_lower for keyword in ['experience', 'employment', 'work history', 'professional experience']):
            # Look ahead for experience details
            for j in range(i+1, min(i+20, len(lines))):
                next_line = lines[j]
                
                # Check for job title
                title = ""
                for pattern in job_titles:
                    match = re.search(pattern, next_line, re.IGNORECASE)
                    if match:
                        title = match.group(0).strip()
                        break
                
                if title:
                    # Look for company
                    company = ""
                    for pattern in company_indicators:
                        match = re.search(pattern, next_line, re.IGNORECASE)
                        if match:
                            company = match.group(0).strip()
                            break
                    
                    # Look for dates
                    start_date = ""
                    end_date = ""
                    date_match = re.search(date_pattern, next_line, re.IGNORECASE)
                    if date_match:
                        start_date = date_match.group(1)
                        end_date = date_match.group(2)
                    
                    experience.append({
                        "title": title,
                        "company": company,
                        "start_date": start_date,
                        "end_date": end_date
                    })
    
    # If no structured experience found, try to find job titles
    if not experience:
        for pattern in job_titles:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                experience.append({
                    "title": match.strip(),
                    "company": "",
                    "start_date": "",
                    "end_date": ""
                })
    
    return experience


def extract_contact_info(text: str) -> Dict[str, Optional[str]]:
    """
    Extract contact information from resume text.
    
    Args:
        text: Resume text
        
    Returns:
        Dictionary with contact information
    """
    contact = {
        "email": None,
        "phone": None,
        "linkedin": None,
        "github": None,
        "location": None
    }
    
    # Email pattern
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    email_match = re.search(email_pattern, text)
    if email_match:
        contact["email"] = email_match.group(0)
    
    # Phone pattern
    phone_pattern = r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[0-9]{1,4}[-\s\.]?[0-9]{1,4}[-\s\.]?[0-9]{1,9}'
    phone_match = re.search(phone_pattern, text)
    if phone_match:
        contact["phone"] = phone_match.group(0)
    
    # LinkedIn pattern
    linkedin_pattern = r'(?:linkedin\.com/in/|linkedin\.com/pub/)([A-Za-z0-9_-]+)'
    linkedin_match = re.search(linkedin_pattern, text, re.IGNORECASE)
    if linkedin_match:
        contact["linkedin"] = f"https://linkedin.com/in/{linkedin_match.group(1)}"
    
    # GitHub pattern
    github_pattern = r'(?:github\.com/)([A-Za-z0-9_-]+)'
    github_match = re.search(github_pattern, text, re.IGNORECASE)
    if github_match:
        contact["github"] = f"https://github.com/{github_match.group(1)}"
    
    # Location pattern (city, state/country)
    location_pattern = r'([A-Z][a-z]+(?:\s[A-Z][a-z]+)*),\s*([A-Z]{2}|[A-Z][a-z]+)'
    location_match = re.search(location_pattern, text)
    if location_match:
        contact["location"] = location_match.group(0)
    
    return contact


def extract_summary(text: str) -> Optional[str]:
    """
    Extract summary/objective from resume text.
    
    Args:
        text: Resume text
        
    Returns:
        Summary text or None
    """
    summary_keywords = ['summary', 'objective', 'profile', 'about me', 'professional summary']
    lines = text.split('\n')
    
    for i, line in enumerate(lines):
        line_lower = line.lower().strip()
        
        if any(keyword in line_lower for keyword in summary_keywords):
            # Collect the next few lines as summary
            summary_lines = []
            for j in range(i+1, min(i+5, len(lines))):
                next_line = lines[j].strip()
                if next_line and not any(kw in next_line.lower() for kw in ['experience', 'education', 'skills', 'work']):
                    summary_lines.append(next_line)
                else:
                    break
            
            if summary_lines:
                return ' '.join(summary_lines)
    
    return None


def generate_metadata(filename: str, text: str) -> Dict:
    """
    Generate comprehensive metadata from resume text.
    
    Args:
        filename: Original filename
        text: Extracted text from resume
        
    Returns:
        Dictionary with all extracted information
    """
    return {
        "filename": filename,
        "upload_timestamp": datetime.utcnow().isoformat(),
        "raw_text": text[:500],  # Preview only (first 500 characters)
        "word_count": len(text.split()),
        "skills": extract_skills(text),
        "education": extract_education(text),
        "experience": extract_experience(text),
        "contact_info": extract_contact_info(text),
        "summary": extract_summary(text)
    }


def save_to_json(metadata: Dict) -> str:
    """
    Save metadata to a JSON file.
    
    Args:
        metadata: Metadata dictionary
        
    Returns:
        Path to the saved JSON file
    """
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"resume_{timestamp}.json"
    filepath = os.path.join(DATA_DIR, filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    return filepath


@app.route('/')
def root():
    """Root endpoint with API information"""
    return jsonify({
        "message": "Resume Parser API",
        "version": "1.0.0",
        "endpoints": {
            "POST /upload": "Upload a .docx resume file",
            "GET /health": "Health check endpoint",
            "GET /resumes": "List all processed resumes",
            "GET /resumes/<filename>": "Get a specific resume"
        }
    })


@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    })


@app.route('/upload', methods=['POST'])
def upload_resume():
    """
    Upload and parse a .docx resume file.
    
    Returns:
        JSON with extracted metadata
    """
    # Check if file is present
    if 'file' not in request.files:
        return jsonify({
            "error": "No file provided",
            "message": "Please provide a .docx file using the 'file' field"
        }), 400
    
    file = request.files['file']
    
    # Check if file is selected
    if file.filename == '':
        return jsonify({
            "error": "No file selected",
            "message": "Please select a file to upload"
        }), 400
    
    # Validate file type
    if not file.filename.endswith('.docx'):
        return jsonify({
            "error": "Invalid file type",
            "message": "Only .docx files are supported. Please upload a valid Word document."
        }), 400
    
    try:
        # Save uploaded file with unique filename
        unique_filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)
        file.save(file_path)
        logger.info(f"File saved: {unique_filename}")
        
        # Extract text from document
        text = extract_text_from_docx(file_path)
        
        if not text.strip():
            return jsonify({
                "error": "No text extracted",
                "message": "No text could be extracted from the document. Please ensure the file contains readable text."
            }), 400
        
        # Generate metadata
        metadata = generate_metadata(file.filename, text)
        
        # Save to JSON
        json_path = save_to_json(metadata)
        
        # Return metadata
        return jsonify(metadata), 200
        
    except Exception as e:
        return jsonify({
            "error": "Processing error",
            "message": f"An error occurred while processing the resume: {str(e)}"
        }), 500


@app.route('/resumes', methods=['GET'])
def list_resumes():
    """
    List all processed resumes stored in the data directory.
    
    Returns:
        JSON list of resume filenames
    """
    try:
        files = [f for f in os.listdir(DATA_DIR) if f.endswith('.json')]
        return jsonify({
            "resumes": files,
            "count": len(files)
        }), 200
    except Exception as e:
        return jsonify({
            "error": "Listing error",
            "message": f"Error listing resumes: {str(e)}"
        }), 500


@app.route('/resumes/<filename>', methods=['GET'])
def get_resume(filename):
    """
    Retrieve a specific resume by filename.
    
    Args:
        filename: Name of the JSON file
        
    Returns:
        JSON with resume metadata
    """
    try:
        filepath = os.path.join(DATA_DIR, filename)
        if not os.path.exists(filepath):
            return jsonify({
                "error": "Not found",
                "message": f"Resume '{filename}' not found"
            }), 404
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return jsonify(data), 200
    except Exception as e:
        return jsonify({
            "error": "Retrieval error",
            "message": f"Error retrieving resume: {str(e)}"
        }), 500


if __name__ == "__main__":
    print("Starting Resume Parser API...")
    print("API Documentation: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    print("-" * 50)
    app.run(host='0.0.0.0', port=5000, debug=True)
