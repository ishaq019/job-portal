"""
Simple Job Matcher for compatibility
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class SimpleJobMatcher:
    """
    Simple job matcher that matches jobs to resumes based on keyword overlap.
    """
    
    def __init__(self):
        """Initialize the job matcher."""
        self.is_loaded = True  # For compatibility
    
    def is_fitted(self) -> bool:
        """Check if the matcher is fitted/ready for use."""
        return True
    
    def calculate_match_score(self, resume_text: str, job_text: str) -> float:
        """
        Calculate match score between a resume and a job.
        Returns a score from 0 to 100.
        """
        if not resume_text or not job_text:
            return 0.0
        
        # Simple keyword matching
        resume_words = set(word.lower() for word in resume_text.split() if len(word) > 3)
        job_words = set(word.lower() for word in job_text.split() if len(word) > 3)
        
        # Remove common stop words
        stop_words = {
            'this', 'that', 'with', 'have', 'will', 'from', 'they', 'been', 
            'were', 'said', 'each', 'which', 'their', 'time', 'about', 'would', 
            'there', 'could', 'other', 'more', 'very', 'what', 'know', 'just', 
            'first', 'into', 'over', 'think', 'also', 'your', 'work', 'life', 
            'only', 'still', 'should', 'after', 'being', 'made', 'before', 
            'here', 'through', 'when', 'where', 'much', 'some', 'these', 
            'many', 'then', 'them', 'well'
        }
        
        resume_words = resume_words - stop_words
        job_words = job_words - stop_words
        
        if not job_words:
            return 0.0
        
        # Calculate match score based on keyword overlap
        overlap = resume_words.intersection(job_words)
        match_score = len(overlap) / len(job_words) * 100
        
        return round(match_score, 2)
    
    def match_resume_to_job(self, resume_text: str, job_text: str) -> float:
        """
        Match a resume to a job and return the score.
        Alias for calculate_match_score for compatibility.
        """
        return self.calculate_match_score(resume_text, job_text)


# Global instance
_job_matcher = None

def get_job_matcher() -> SimpleJobMatcher:
    """Get the global job matcher instance."""
    global _job_matcher
    if _job_matcher is None:
        _job_matcher = SimpleJobMatcher()
        logger.info("Simple job matcher initialized")
    return _job_matcher

