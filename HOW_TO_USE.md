# How to Upload Resume and Get JSON Metadata

## Quick Start

The API is currently running on **http://localhost:5000**

## Method 1: Using the Web Interface (Easiest)

1. Open your browser and go to: **http://localhost:5000**
2. You'll see the API information page
3. Use the interactive API documentation at: **http://localhost:5000/docs** (if available)

## Method 2: Using cURL (Command Line)

### Upload a Resume
```bash
curl -X POST "http://localhost:5000/upload" \
  -F "file=@/path/to/your/resume.docx"
```

**Example:**
```bash
curl -X POST "http://localhost:5000/upload" \
  -F "file=@C:\Users\ADITI YADAV\Downloads\my_resume.docx"
```

### List All Processed Resumes
```bash
curl -X GET "http://localhost:5000/resumes"
```

### Get a Specific Resume JSON
```bash
curl -X GET "http://localhost:5000/resumes/resume_20260331_161926.json"
```

## Method 3: Using Python

Create a file called `upload_resume.py`:

```python
import requests

# Upload resume
url = "http://localhost:5000/upload"
file_path = "path/to/your/resume.docx"

with open(file_path, 'rb') as f:
    files = {'file': (file_path, f, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
    response = requests.post(url, files=files)

if response.status_code == 200:
    data = response.json()
    print("Upload successful!")
    print(f"Filename: {data['filename']}")
    print(f"Skills found: {len(data['skills'])}")
    print(f"Education entries: {len(data['education'])}")
    print(f"Experience entries: {len(data['experience'])}")
    
    # Save JSON to file
    import json
    with open('resume_metadata.json', 'w') as f:
        json.dump(data, f, indent=2)
    print("Metadata saved to resume_metadata.json")
else:
    print(f"Error: {response.json()}")
```

Run it:
```bash
python upload_resume.py
```

## Method 4: Using JavaScript (Browser/Fetch)

```javascript
// Upload resume
const formData = new FormData();
formData.append('file', fileInput.files[0]);

fetch('http://localhost:5000/upload', {
  method: 'POST',
  body: formData
})
.then(response => response.json())
.then(data => {
  console.log('Upload successful!', data);
  // Download as JSON file
  const blob = new Blob([JSON.stringify(data, null, 2)], {type: 'application/json'});
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = 'resume_metadata.json';
  a.click();
});
```

## Method 5: Using Postman

1. Open Postman
2. Create a new POST request to: `http://localhost:5000/upload`
3. Go to the "Body" tab
4. Select "form-data"
5. Add a key named `file` (type: File)
6. Click "Select Files" and choose your .docx resume
7. Click "Send"
8. The JSON response will be displayed
9. Copy the JSON and save it to a file

## Where to Find Your JSON Files

All processed resumes are automatically saved in the `data/` directory:

```
data/
├── resume_20260331_161926.json
├── resume_20260331_162045.json
└── resume_20260331_162130.json
```

Each JSON file contains:
- `filename`: Original filename
- `upload_timestamp`: When it was uploaded
- `raw_text`: Full extracted text
- `word_count`: Number of words
- `skills`: List of detected skills
- `education`: Education entries
- `experience`: Work experience entries
- `contact_info`: Email, phone, LinkedIn, GitHub, location
- `summary`: Professional summary (if found)

## Example JSON Output

```json
{
  "filename": "my_resume.docx",
  "upload_timestamp": "2026-03-31T16:19:26.123456",
  "raw_text": "John Doe\nEmail: john.doe@email.com...",
  "word_count": 162,
  "skills": ["Python", "JavaScript", "React", "AWS", "Docker"],
  "education": [
    {
      "degree": "Bachelor of Science in Computer Science",
      "university": "University of California",
      "year": "2018"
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
  "summary": "Experienced software engineer with 5+ years..."
}
```

## Troubleshooting

### Server not running?
Start it with:
```bash
python app.py
```

### Wrong file type?
Only `.docx` files are supported. Convert your PDF or .doc to .docx first.

### No text extracted?
Make sure your .docx file contains readable text (not just images).

## API Endpoints Summary

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/health` | GET | Health check |
| `/upload` | POST | Upload resume |
| `/resumes` | GET | List all resumes |
| `/resumes/<filename>` | GET | Get specific resume |
