# Resume Parser API

A clean, working API that accepts .docx resume files, extracts text, generates metadata (skills, education, experience, contact info), stores it in JSON format, and returns responses via API.

## Features

✅ **Accepts .docx resume files** - Upload Microsoft Word documents  
✅ **Extracts text** - Parses paragraphs and tables from documents  
✅ **Generates metadata** - Identifies skills, education, experience, and contact information  
✅ **Stores in JSON format** - Saves processed data to JSON files  
✅ **Returns response via API** - RESTful API with JSON responses  

## Tech Stack

- **FastAPI** - Modern, fast web framework for building APIs
- **python-docx** - Library for reading .docx files
- **Pydantic** - Data validation using Python type annotations
- **Uvicorn** - ASGI server for running FastAPI

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup

1. **Clone or download this project**

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the API server**
   ```bash
   python app.py
   ```

   Or using uvicorn directly:
   ```bash
   uvicorn app:app --host 0.0.0.0 --port 8000 --reload
   ```

4. **Access the API**
   - API: http://localhost:8000
   - Interactive API docs: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

## API Endpoints

### 1. Root Endpoint
```
GET /
```
Returns API information and available endpoints.

**Response:**
```json
{
  "message": "Resume Parser API",
  "version": "1.0.0",
  "endpoints": {
    "POST /upload": "Upload a .docx resume file",
    "GET /health": "Health check endpoint"
  }
}
```

### 2. Health Check
```
GET /health
```
Returns the health status of the API.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z"
}
```

### 3. Upload Resume
```
POST /upload
```
Upload and parse a .docx resume file.

**Request:**
- Content-Type: `multipart/form-data`
- Body: Form data with a file field named `file`

**Response:**
```json
{
  "filename": "resume.docx",
  "upload_timestamp": "2024-01-15T10:30:00.000Z",
  "raw_text": "Full extracted text from the resume...",
  "word_count": 450,
  "skills": ["Python", "JavaScript", "React", "SQL", "AWS"],
  "education": [
    {
      "degree": "Bachelor of Science in Computer Science",
      "university": "University of Technology",
      "year": "2020"
    }
  ],
  "experience": [
    {
      "title": "Software Engineer",
      "company": "Tech Corp Inc.",
      "start_date": "Jan 2021",
      "end_date": "Present"
    }
  ],
  "contact_info": {
    "email": "john.doe@email.com",
    "phone": "+1-555-123-4567",
    "linkedin": "https://linkedin.com/in/johndoe",
    "github": "https://github.com/johndoe",
    "location": "San Francisco, CA"
  },
  "summary": "Experienced software engineer with 5+ years of expertise..."
}
```

**Error Responses:**
- `400 Bad Request`: Invalid file type (only .docx supported) or no text extracted
- `500 Internal Server Error`: Processing error

### 4. List All Resumes
```
GET /resumes
```
List all processed resumes stored in the data directory.

**Response:**
```json
{
  "resumes": ["resume_20240115_103000.json", "resume_20240115_113000.json"],
  "count": 2
}
```

### 5. Get Specific Resume
```
GET /resumes/{filename}
```
Retrieve a specific resume by filename.

**Response:**
Returns the same structure as the upload endpoint response.

**Error Responses:**
- `404 Not Found`: Resume file not found
- `500 Internal Server Error`: Retrieval error

## Usage Examples

### Using cURL

**Upload a resume:**
```bash
curl -X POST "http://localhost:8000/upload" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@/path/to/resume.docx"
```

**List all resumes:**
```bash
curl -X GET "http://localhost:8000/resumes" \
  -H "accept: application/json"
```

**Get a specific resume:**
```bash
curl -X GET "http://localhost:8000/resumes/resume_20240115_103000.json" \
  -H "accept: application/json"
```

### Using Python (requests library)

```python
import requests

# Upload a resume
url = "http://localhost:8000/upload"
files = {"file": open("resume.docx", "rb")}
response = requests.post(url, files=files)
print(response.json())

# List all resumes
response = requests.get("http://localhost:8000/resumes")
print(response.json())

# Get a specific resume
response = requests.get("http://localhost:8000/resumes/resume_20240115_103000.json")
print(response.json())
```

### Using JavaScript (fetch API)

```javascript
// Upload a resume
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:8000/upload', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => console.log(data));

// List all resumes
fetch('http://localhost:8000/resumes')
.then(response => response.json())
.then(data => console.log(data));
```

## Project Structure

```
.
├── app.py              # Main FastAPI application
├── requirements.txt    # Python dependencies
├── README.md          # This file
├── uploads/           # Directory for uploaded .docx files
└── data/              # Directory for stored JSON files
```

## Metadata Extraction Details

### Skills Detection
The API detects skills using pattern matching for:
- Programming Languages (Python, Java, JavaScript, etc.)
- Web Technologies (React, Angular, Django, etc.)
- Databases (SQL, MongoDB, PostgreSQL, etc.)
- Cloud & DevOps (AWS, Docker, Kubernetes, etc.)
- Data Science & ML (TensorFlow, PyTorch, Pandas, etc.)
- Soft Skills (Leadership, Communication, etc.)
- Tools (Microsoft Office, JIRA, Tableau, etc.)

### Education Extraction
Identifies:
- Degree types (Bachelor, Master, PhD, MBA, etc.)
- University/College names
- Graduation years

### Experience Extraction
Extracts:
- Job titles
- Company names
- Employment dates

### Contact Information
Detects:
- Email addresses
- Phone numbers
- LinkedIn profiles
- GitHub profiles
- Location information

## Customization

### Adding New Skills
Edit the `skill_patterns` list in the `extract_skills()` function in `app.py`:

```python
skill_patterns = [
    # Add your custom patterns here
    r'\b(YourSkill1|YourSkill2|YourSkill3)\b',
    # ... existing patterns
]
```

### Modifying Extraction Logic
Each extraction function can be customized:
- `extract_skills()` - Skills detection
- `extract_education()` - Education parsing
- `extract_experience()` - Experience extraction
- `extract_contact_info()` - Contact information
- `extract_summary()` - Summary/objective extraction

## Error Handling

The API includes comprehensive error handling:
- File type validation
- Empty document detection
- JSON parsing errors
- File system errors

All errors return appropriate HTTP status codes and descriptive messages.

## Security Considerations

- Only .docx files are accepted
- Files are stored locally (consider adding file size limits for production)
- No authentication implemented (add as needed for production)

## Future Enhancements

- [ ] Support for .pdf files
- [ ] Support for .doc files (older Word format)
- [ ] Machine learning-based skill extraction
- [ ] Database integration (PostgreSQL, MongoDB)
- [ ] User authentication
- [ ] Rate limiting
- [ ] File size limits
- [ ] Batch processing
- [ ] Export to different formats (CSV, Excel)

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or contributions, please refer to the project repository.
