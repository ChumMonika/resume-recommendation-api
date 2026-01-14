# 🎯 Resume-Job Recommendation API

AI-powered job recommendation system using TF-IDF and Cosine Similarity for large datasets with caching.

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Clone repository
git clone <your-repo-url>
cd resume-recommendation-api

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Locally
```bash
# Start the API server
uvicorn api.main:app --reload

# API will be available at:
# http://localhost:8000

# Interactive docs:
# http://localhost:8000/docs
```

### 3. Test API
```bash
# Run tests
pytest tests/test_api.py -v
```

---

## 📡 API Endpoints

### 1. Health Check
```bash
GET /health
```

### 2. Get Dataset Info
```bash
GET /dataset/info
```

### 3. Recommend Jobs
```bash
POST /recommend
Content-Type: application/json

{
  "resume_text": "Senior Python Developer with 5 years experience...",
  "top_n": 10
}
```

### 4. Upload Resume & Recommend
```bash
POST /upload
Content-Type: multipart/form-data

file: [your_resume.pdf]
top_n: 10
```

Response format for /recommend:
```json
{
  "recommendations": [
    {
      "job_id": "12345",
      "job_title": "Senior Python Developer",
      "score": 0.85
    }
  ]
}
```

Response format for /upload:
```json
{
  "extracted_text": "senior python developer with 5 years experience...",
  "extracted_text_length": 245,
  "recommendations": [
    {
      "job_id": "12345",
      "job_title": "Senior Python Developer",
      "score": 0.85
    }
  ]
}
```

## 💡 Usage Examples

### Python Example
```python
import requests

# Text-based recommendation
url = "http://localhost:8000/recommend"
payload = {
    "resume_text": """
        Senior Python Developer with 5 years experience.
        Skills: Python, Django, PostgreSQL, Docker, AWS
        Built scalable web applications and REST APIs.
    """,
    "top_n": 5
}

response = requests.post(url, json=payload)
jobs = response.json()

for job in jobs['recommendations']:
    print(f"{job['job_title']} (ID: {job['job_id']})")
    print(f"Score: {job['score']:.3f}\n")
```

### JavaScript Example
```javascript
// File upload
const formData = new FormData();
formData.append('file', resumeFile);
formData.append('top_n', '10');

fetch('http://localhost:8000/upload', {
  method: 'POST',
  body: formData
})
.then(res => res.json())
.then(data => {
  console.log('Extracted Text:', data.extracted_text.substring(0, 100) + '...');
  console.log('Text Length:', data.extracted_text_length);
  console.log('Recommendations:', data.recommendations);
});
```

### cURL Example
```bash
# Text recommendation
curl -X POST "http://localhost:8000/recommend/text" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Python developer with Django experience",
    "top_n": 5
  }'

# File upload
curl -X POST "http://localhost:8000/recommend/file" \
  -F "file=@resume.pdf" \
  -F "top_n=10"
```

---

## 📊 Dataset Format

Your `data/jobs_dataset.csv` should have these columns:

| Column | Required | Description |
|--------|----------|-------------|
| `job_id` | Yes | Unique identifier |
| `job_title` | Yes | Job position name |
| `company` | Yes | Company name |
| `required_skills` | Yes | Comma-separated skills |
| `experience_required` | Yes | Years of experience |
| `job_description` | Yes | Full job description |
| `location` | Yes | Job location |

---

## 🐳 Docker Deployment

### Build Image
```bash
docker build -t resume-api .
```

### Run Container
```bash
docker run -p 8000:8000 resume-api
```

---

## ☁️ Cloud Deployment

### Deploy to Render
1. Create account at [render.com](https://render.com)
2. Click "New +" → "Web Service"
3. Connect your GitHub repo
4. Build command: `pip install -r requirements.txt`
5. Start command: `uvicorn api.main:app --host 0.0.0.0 --port $PORT`

### Deploy to Railway
1. Install Railway CLI: `npm i -g @railway/cli`
2. Run: `railway login`
3. Run: `railway init`
4. Run: `railway up`

---

## 📝 Accepted Resume Formats

- ✅ PDF (.pdf)
- ✅ Word Document (.docx)
- ✅ Plain Text (.txt)
- ✅ Raw text in request body

**Requirements:**
- Minimum 50 characters
- Maximum 5MB file size
- Text-based (no image-only PDFs)

---

## 🔧 Project Structure

```
resume-recommendation-api/
├── cache/
│   ├── vectorizer.joblib
│   ├── matrix.joblib
│   ├── job_ids.joblib
│   └── job_titles.joblib
├── data/
│   └── jobs_final.csv
├── models/
│   └── recommender.py
├── api/
│   ├── main.py
│   ├── schemas.py
│   └── utils.py
├── tests/
│   └── test_api.py
├── requirements.txt
├── Dockerfile
├── .gitignore
└── README.md
```

---

## 🤝 Integration Guide for Frontend Team

### Step 1: Test API
Visit `https://your-api-url.com/docs` to see interactive documentation.

### Step 2: Call API from Frontend
```javascript
// Example React code
const handleResumeUpload = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  formData.append('top_n', '10');
  
  const response = await fetch('YOUR_API_URL/upload', {
    method: 'POST',
    body: formData
  });
  
  const data = await response.json();
  setRecommendations(data.recommendations);
};
```

### Step 3: Display Results
Each recommendation includes:
- `job_id`: Unique job identifier
- `job_title`: Job title
- `score`: Similarity score (0-1)

---

## 📞 Support

For issues or questions, contact: [your-email@example.com]

---

## 📄 License

MIT License