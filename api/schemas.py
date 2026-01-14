"""
API Request/Response Models
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class ResumeTextRequest(BaseModel):
    """Request with resume as plain text"""
    resume_text: str = Field(..., min_length=50, description="Resume content as text")
    top_n: int = Field(default=10, ge=1, le=50, description="Number of recommendations")
    
    class Config:
        json_schema_extra = {
            "example": {
                "resume_text": "Senior Python Developer with 5 years experience in Django...",
                "top_n": 10
            }
        }


class JobRecommendation(BaseModel):
    """Single job recommendation"""
    job_id: str
    job_title: str
    score: float = Field(..., ge=0, le=1)


class RecommendationResponse(BaseModel):
    """API response with recommendations"""
    recommendations: List[JobRecommendation]


class UploadResponse(BaseModel):
    """Response for resume upload with extracted text and recommendations"""
    extracted_text: str
    extracted_text_length: int
    recommendations: List[JobRecommendation]
    
    class Config:
        json_schema_extra = {
            "example": {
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
        }


class ErrorResponse(BaseModel):
    """Error response"""
    success: bool = False
    error: str
    detail: Optional[str] = None