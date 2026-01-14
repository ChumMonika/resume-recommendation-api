"""
Job Recommendation Engine using TF-IDF + Cosine Similarity

This system performs DOCUMENT SIMILARITY MATCHING between resume text 
and job descriptions. It does NOT extract specific skills, education, 
or experience - instead, it finds jobs whose descriptions are most 
similar to the entire resume document.

This approach ensures comprehensive matching but requires good text 
extraction from resumes. If extraction misses key content, users can 
manually add missing information through the frontend.
"""
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import joblib
import os


class JobRecommender:
    def __init__(self, jobs_csv_path: str = 'data/jobs_final.csv', cache_dir: str = 'cache'):
        """
        Initialize recommender with job dataset
        
        Args:
            jobs_csv_path: Path to CSV file with job listings
            cache_dir: Directory to store/load cached TF-IDF data
        """
        self.jobs_csv_path = jobs_csv_path
        self.cache_dir = cache_dir
        self.vectorizer = None
        self.job_vectors = None
        self.job_ids = None
        self.job_titles = None
        
        if not os.path.exists(self.cache_dir):
            os.makedirs(self.cache_dir)
        
        self.load_or_build_cache()
    
    def load_or_build_cache(self):
        vectorizer_path = os.path.join(self.cache_dir, 'vectorizer.joblib')
        matrix_path = os.path.join(self.cache_dir, 'matrix.joblib')
        ids_path = os.path.join(self.cache_dir, 'job_ids.joblib')
        titles_path = os.path.join(self.cache_dir, 'job_titles.joblib')
        
        if all(os.path.exists(p) for p in [vectorizer_path, matrix_path, ids_path, titles_path]):
            print("Loading cached TF-IDF data...")
            self.vectorizer = joblib.load(vectorizer_path)
            self.job_vectors = joblib.load(matrix_path)
            self.job_ids = joblib.load(ids_path)
            self.job_titles = joblib.load(titles_path)
            print("Cache loaded successfully.")
        else:
            print("Building TF-IDF from scratch...")
            self.build_and_cache()
    
    def build_and_cache(self):
        self.df = pd.read_csv(self.jobs_csv_path)
        self.job_ids = self.df['job_id'].tolist()
        self.job_titles = self.df['job_title'].tolist()
        texts = self.df['job_text'].tolist()
        
        self.vectorizer = TfidfVectorizer(
            max_features=5000,  # Limit features for memory
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.job_vectors = self.vectorizer.fit_transform(texts)
        
        # Save cache
        joblib.dump(self.vectorizer, os.path.join(self.cache_dir, 'vectorizer.joblib'))
        joblib.dump(self.job_vectors, os.path.join(self.cache_dir, 'matrix.joblib'))
        joblib.dump(self.job_ids, os.path.join(self.cache_dir, 'job_ids.joblib'))
        joblib.dump(self.job_titles, os.path.join(self.cache_dir, 'job_titles.joblib'))
        print("TF-IDF built and cached.")
    
    def recommend(self, resume_text: str, top_n: int = 10):
        """
        Recommend top N jobs based on resume text
        
        This uses document similarity matching - the entire resume text
        is compared against entire job descriptions using TF-IDF vectors.
        Not skill-based extraction, but full document matching.
        
        Args:
            resume_text: User's resume as string
            top_n: Number of recommendations to return
            
        Returns:
            List of dictionaries with job_id, job_title, score
        """
        # Transform resume text using same vectorizer
        resume_vector = self.vectorizer.transform([resume_text])
        
        # Calculate cosine similarity
        similarities = cosine_similarity(resume_vector, self.job_vectors).flatten()
        
        # Get top N indices
        top_indices = similarities.argsort()[-top_n:][::-1]
        
        # Build results
        recommendations = []
        for idx in top_indices:
            recommendations.append({
                'job_id': str(self.job_ids[idx]),
                'job_title': self.job_titles[idx],
                'score': float(similarities[idx])
            })
        
        return recommendations