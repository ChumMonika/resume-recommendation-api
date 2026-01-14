"""
API Tests
"""
from fastapi.testclient import TestClient
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.main import app
from models.recommender import JobRecommender

# Initialize recommender for tests
recommender = JobRecommender()
app.state.recommender = recommender  # Inject into app state

client = TestClient(app)


def test_root():
    """Test root endpoint"""
    response = client.get("/")
    assert response.status_code == 200
    assert "Resume Recommendation API" in response.json()["message"]


def test_recommend():
    """Test recommend endpoint"""
    payload = {
        "resume_text": "Python developer with machine learning experience. Skills include Python, TensorFlow, scikit-learn, pandas, numpy. Experience with data analysis, model training, and deployment of ML models in production environments.",
        "top_n": 5
    }
    response = client.post("/recommend", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "recommendations" in data
    assert isinstance(data["recommendations"], list)
    if data["recommendations"]:
        rec = data["recommendations"][0]
        assert "job_id" in rec
        assert "job_title" in rec
        assert "score" in rec
        assert isinstance(rec["score"], float)
        assert 0 <= rec["score"] <= 1


def test_upload_resume():
    """Test upload resume endpoint"""
    # Create a dummy text file
    import io
    file_content = b"Python developer with 5 years experience in Django and Flask."
    files = {"file": ("resume.txt", io.BytesIO(file_content), "text/plain")}
    data = {"top_n": "3"}
    
    response = client.post("/upload", files=files, data=data)
    assert response.status_code == 200
    data = response.json()
    assert "extracted_text" in data
    assert "extracted_text_length" in data
    assert "recommendations" in data
    assert isinstance(data["recommendations"], list)
    assert data["extracted_text_length"] > 0