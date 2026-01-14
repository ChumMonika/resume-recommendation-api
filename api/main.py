"""
FastAPI Resume Recommendation Service
"""
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException, Form, Depends
from fastapi.responses import JSONResponse
import shutil
import os
from api.schemas import ResumeTextRequest, RecommendationResponse, UploadResponse, JobRecommendation
from api.utils import parse_resume_file, clean_resume_text
from models.recommender import JobRecommender

# Global recommender instance
recommender = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    global recommender
    print("Loading job recommender...")
    recommender = JobRecommender()
    app.state.recommender = recommender  # Also store in app state
    print("Recommender ready!")
    yield
    # Shutdown
    print("Shutting down...")

app = FastAPI(
    title="Resume Recommendation API",
    version="2.0.0",
    lifespan=lifespan
)

def get_recommender():
    rec = recommender or getattr(app.state, 'recommender', None)
    if rec is None:
        raise HTTPException(status_code=503, detail="Recommender not loaded")
    return rec

@app.post("/recommend", response_model=RecommendationResponse)
async def recommend_jobs(request: ResumeTextRequest, rec: JobRecommender = Depends(get_recommender)):
    """
    Recommend jobs based on resume text
    """
    recommendations = rec.recommend(request.resume_text, request.top_n)
    return RecommendationResponse(recommendations=recommendations)

@app.post("/upload", response_model=UploadResponse)
async def upload_resume(
    file: UploadFile = File(...),
    top_n: int = Form(default=10, ge=1, le=50),
    rec: JobRecommender = Depends(get_recommender)
):
    """
    Upload resume file, extract text, and get job recommendations.
    
    This endpoint performs document similarity matching between the 
    uploaded resume and job descriptions. Users can see the extracted 
    text to verify parsing quality before trusting recommendations.
    """
    # Read file content
    file_content = await file.read()
    
    # Parse text
    try:
        raw_text = parse_resume_file(file_content, file.filename)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    # Clean text
    cleaned_text = clean_resume_text(raw_text)
    
    # Validate minimum length
    if len(cleaned_text) < 50:
        raise HTTPException(status_code=400, detail="Extracted text too short. Please ensure resume has sufficient content.")
    
    # Print preview for debugging
    preview = cleaned_text[:200] + "..." if len(cleaned_text) > 200 else cleaned_text
    print(f"📄 Extracted text preview: {preview}")
    print(f"📏 Text length: {len(cleaned_text)} characters")
    
    # Get recommendations
    recommendations = rec.recommend(cleaned_text, top_n)
    
    return UploadResponse(
        extracted_text=cleaned_text,
        extracted_text_length=len(cleaned_text),
        recommendations=recommendations
    )

@app.get("/")
async def root():
    return {"message": "Resume Recommendation API v2.0", "status": "ready" if recommender else "loading"}
