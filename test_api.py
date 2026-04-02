"""
Test script for Resume Parser API
This script demonstrates how to use the API and verifies its functionality.
"""

import requests
import json
import os
from docx import Document

# API base URL
BASE_URL = "http://localhost:5000"

def create_sample_resume():
    """Create a sample .docx resume for testing"""
    doc = Document()
    
    # Add title
    doc.add_heading('John Doe', 0)
    
    # Add contact info
    doc.add_paragraph('Email: john.doe@email.com | Phone: +1-555-123-4567')
    doc.add_paragraph('LinkedIn: linkedin.com/in/johndoe | GitHub: github.com/johndoe')
    doc.add_paragraph('Location: San Francisco, CA')
    
    # Add summary
    doc.add_heading('Professional Summary', level=1)
    doc.add_paragraph(
        'Experienced software engineer with 5+ years of expertise in full-stack development. '
        'Proficient in Python, JavaScript, and cloud technologies. Strong problem-solving skills '
        'and a passion for building scalable applications.'
    )
    
    # Add skills
    doc.add_heading('Skills', level=1)
    doc.add_paragraph('Programming Languages: Python, JavaScript, TypeScript, Java, SQL')
    doc.add_paragraph('Web Technologies: React, Node.js, Django, FastAPI, HTML, CSS')
    doc.add_paragraph('Databases: PostgreSQL, MongoDB, Redis, MySQL')
    doc.add_paragraph('Cloud & DevOps: AWS, Docker, Kubernetes, Git, CI/CD')
    doc.add_paragraph('Soft Skills: Leadership, Communication, Teamwork, Problem-solving')
    
    # Add experience
    doc.add_heading('Professional Experience', level=1)
    
    doc.add_heading('Senior Software Engineer', level=2)
    doc.add_paragraph('Tech Corp Inc. | Jan 2021 - Present')
    doc.add_paragraph('• Led development of microservices architecture')
    doc.add_paragraph('• Mentored junior developers and conducted code reviews')
    doc.add_paragraph('• Improved system performance by 40%')
    
    doc.add_heading('Software Engineer', level=2)
    doc.add_paragraph('StartupXYZ | Jun 2018 - Dec 2020')
    doc.add_paragraph('• Developed RESTful APIs using Django and Flask')
    doc.add_paragraph('• Built responsive web applications with React')
    doc.add_paragraph('• Implemented automated testing and CI/CD pipelines')
    
    # Add education
    doc.add_heading('Education', level=1)
    
    doc.add_heading('Bachelor of Science in Computer Science', level=2)
    doc.add_paragraph('University of California, Berkeley | 2014 - 2018')
    doc.add_paragraph('GPA: 3.8/4.0')
    
    # Save the document
    sample_path = os.path.join("uploads", "sample_resume.docx")
    os.makedirs("uploads", exist_ok=True)
    doc.save(sample_path)
    print(f"[OK] Created sample resume: {sample_path}")
    return sample_path


def test_health_check():
    """Test the health check endpoint"""
    print("\n=== Testing Health Check ===")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_root_endpoint():
    """Test the root endpoint"""
    print("\n=== Testing Root Endpoint ===")
    try:
        response = requests.get(f"{BASE_URL}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_upload_resume(file_path):
    """Test uploading a resume"""
    print("\n=== Testing Resume Upload ===")
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (os.path.basename(file_path), f, 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')}
            response = requests.post(f"{BASE_URL}/upload", files=files)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n[OK] Upload successful!")
            print(f"\nExtracted Information:")
            print(f"  Filename: {data['filename']}")
            print(f"  Word Count: {data['word_count']}")
            print(f"  Skills ({len(data['skills'])}): {', '.join(data['skills'][:5])}...")
            print(f"  Education: {len(data['education'])} entries")
            print(f"  Experience: {len(data['experience'])} entries")
            print(f"  Contact Info:")
            for key, value in data['contact_info'].items():
                if value:
                    print(f"    {key}: {value}")
            
            if data['summary']:
                print(f"  Summary: {data['summary'][:100]}...")
            
            return True
        else:
            print(f"✗ Upload failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_list_resumes():
    """Test listing all resumes"""
    print("\n=== Testing List Resumes ===")
    try:
        response = requests.get(f"{BASE_URL}/resumes")
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_get_resume(filename):
    """Test getting a specific resume"""
    print(f"\n=== Testing Get Resume: {filename} ===")
    try:
        response = requests.get(f"{BASE_URL}/resumes/{filename}")
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"[OK] Retrieved resume successfully")
            print(f"  Filename: {data['filename']}")
            print(f"  Skills: {len(data['skills'])} found")
            return True
        else:
            print(f"✗ Failed: {response.text}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def test_invalid_file():
    """Test uploading an invalid file type"""
    print("\n=== Testing Invalid File Type ===")
    try:
        # Create a text file
        test_file = "test.txt"
        with open(test_file, 'w') as f:
            f.write("This is a test file")
        
        with open(test_file, 'rb') as f:
            files = {'file': (test_file, f, 'text/plain')}
            response = requests.post(f"{BASE_URL}/upload", files=files)
        
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        # Clean up
        os.remove(test_file)
        
        return response.status_code == 400
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("Resume Parser API - Test Suite")
    print("=" * 60)
    
    # Check if server is running
    print("\nChecking if API server is running...")
    try:
        requests.get(f"{BASE_URL}/health", timeout=2)
        print("[OK] API server is running")
    except:
        print("[FAIL] API server is not running!")
        print("\nPlease start the server first:")
        print("  python app.py")
        return
    
    # Create sample resume
    sample_path = create_sample_resume()
    
    # Run tests
    results = []
    
    results.append(("Health Check", test_health_check()))
    results.append(("Root Endpoint", test_root_endpoint()))
    results.append(("Upload Resume", test_upload_resume(sample_path)))
    results.append(("List Resumes", test_list_resumes()))
    
    # Get the filename of the uploaded resume
    try:
        response = requests.get(f"{BASE_URL}/resumes")
        if response.status_code == 200:
            resumes = response.json().get("resumes", [])
            if resumes:
                results.append(("Get Resume", test_get_resume(resumes[0])))
    except:
        pass
    
    results.append(("Invalid File Type", test_invalid_file()))
    
    # Print summary
    print("\n" + "=" * 60)
    print("Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "[PASS]" if result else "[FAIL]"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n[SUCCESS] All tests passed!")
    else:
        print(f"\n[WARNING] {total - passed} test(s) failed")


if __name__ == "__main__":
    main()
