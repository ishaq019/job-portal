"""
Simplified ATS Resume Analyzer
Works with basic dependencies and provides good functionality
"""

import logging
import re
import json
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import nltk
from collections import Counter
import math

logger = logging.getLogger(__name__)

class SimpleATSAnalyzer:
    """
    Simplified ATS Resume Analyzer that works with basic dependencies.
    Provides comprehensive analysis without heavy ML dependencies.
    """
    
    def __init__(self):
        """Initialize the analyzer with skill databases and patterns."""
        self.is_initialized = False
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize the analyzer system."""
        try:
            logger.info("Initializing Simple ATS Analyzer...")
            
            # Download NLTK data if needed
            try:
                nltk.data.find('tokenizers/punkt')
            except LookupError:
                try:
                    nltk.download('punkt')
                except:
                    logger.warning("Could not download NLTK punkt tokenizer")
            
            try:
                nltk.data.find('corpora/stopwords')
            except LookupError:
                try:
                    nltk.download('stopwords')
                except:
                    logger.warning("Could not download NLTK stopwords")
            
            # Initialize skill database
            self._load_skill_database()
            
            # Initialize scoring patterns
            self._load_scoring_patterns()
            
            self.is_initialized = True
            logger.info("Simple ATS Analyzer initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize ATS Analyzer: {e}")
            self.is_initialized = False
    
    def _load_skill_database(self):
        """Load comprehensive skill database."""
        self.skill_database = {
            "programming_languages": {
                "keywords": [
                    "python", "javascript", "java", "c++", "c#", "ruby", "php", "swift",
                    "kotlin", "go", "rust", "typescript", "scala", "r", "matlab", "sql",
                    "html", "css", "sass", "less"
                ],
                "weight": 3.0,
                "category": "technical"
            },
            "web_technologies": {
                "keywords": [
                    "react", "angular", "vue", "node.js", "nodejs", "express", "django", 
                    "flask", "spring", "laravel", "rails", "webpack", "babel", "jquery"
                ],
                "weight": 2.8,
                "category": "technical"
            },
            "cloud_platforms": {
                "keywords": [
                    "aws", "azure", "google cloud", "gcp", "docker", "kubernetes",
                    "terraform", "ansible", "jenkins", "gitlab ci", "github actions",
                    "circleci", "travis ci"
                ],
                "weight": 3.2,
                "category": "technical"
            },
            "databases": {
                "keywords": [
                    "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
                    "cassandra", "oracle", "sql server", "sqlite", "dynamodb",
                    "firebase", "couchdb"
                ],
                "weight": 2.5,
                "category": "technical"
            },
            "data_science": {
                "keywords": [
                    "machine learning", "deep learning", "data science", "artificial intelligence",
                    "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy", "jupyter",
                    "tableau", "power bi", "data analysis", "statistics"
                ],
                "weight": 3.5,
                "category": "technical"
            },
            "mobile_development": {
                "keywords": [
                    "ios", "android", "swift", "kotlin", "react native", "flutter",
                    "xamarin", "cordova", "ionic", "mobile development"
                ],
                "weight": 2.7,
                "category": "technical"
            },
            "soft_skills": {
                "keywords": [
                    "leadership", "communication", "teamwork", "problem solving",
                    "project management", "agile", "scrum", "mentoring", "collaboration",
                    "analytical thinking", "creativity", "adaptability"
                ],
                "weight": 2.0,
                "category": "soft"
            },
            "certifications": {
                "keywords": [
                    "aws certified", "azure certified", "google cloud certified",
                    "pmp", "scrum master", "cissp", "comptia", "cisco certified",
                    "microsoft certified", "oracle certified"
                ],
                "weight": 2.2,
                "category": "certification"
            },
            "business_skills": {
                "keywords": [
                    "business analysis", "product management", "marketing", "sales",
                    "customer service", "operations", "finance", "accounting",
                    "strategic planning", "risk management"
                ],
                "weight": 1.8,
                "category": "business"
            }
        }
    
    def _load_scoring_patterns(self):
        """Load patterns for scoring different aspects."""
        
        # Action verbs that show impact
        self.action_verbs = [
            "achieved", "built", "created", "delivered", "developed", "designed",
            "implemented", "improved", "increased", "led", "managed", "optimized",
            "reduced", "solved", "trained", "maintained", "coordinated", "executed",
            "established", "enhanced", "streamlined", "automated", "launched"
        ]
        
        # Quantifiable metrics patterns
        self.metrics_patterns = [
            r'\b\d+(?:\.\d+)?%',  # percentages like 25%
            r'\$\d+(?:,\d{3})*(?:\.\d+)?[kmb]?',  # money like $50k, $1.2M
            r'\b\d+(?:,\d{3})*\+?\s*(?:users|customers|clients|people|team members?|employees?)',
            r'\b\d+(?:,\d{3})*\+?\s*(?:projects?|applications?|systems?|products?)',
            r'\b(?:increased|improved|reduced|decreased|grew|boosted|saved)\s+.*?\b\d+(?:\.\d+)?%?',
            r'\b\d+(?:,\d{3})*\+?\s*(?:hours?|days?|weeks?|months?|years?)',
            r'\b\d+(?:,\d{3})*\+?\s*(?:million|thousand|billion)',
        ]
        
        # Experience indicators
        self.experience_patterns = [
            r'(\d+)[\+\s]*(?:years?|yrs?)\s+(?:of\s+)?(?:experience|exp)',
            r'(\d+)[\+\s]*(?:years?|yrs?)\s+(?:in|with|using)',
            r'experience[:\s]+(\d+)[\+\s]*(?:years?|yrs?)',
        ]
        
        # Education patterns
        self.education_keywords = {
            "doctorate": ["phd", "ph.d", "doctorate", "doctoral"],
            "masters": ["master", "masters", "ma", "ms", "msc", "mba", "meng", "m.a", "m.s"],
            "bachelors": ["bachelor", "bachelors", "ba", "bs", "bsc", "beng", "b.a", "b.s"],
            "associates": ["associate", "associates", "aa", "as", "a.a", "a.s"],
            "diploma": ["diploma", "certificate", "certification"]
        }
        
        # Section detection patterns
        self.section_patterns = {
            "summary": [r'\b(?:summary|profile|objective|about|overview)\b'],
            "experience": [r'\b(?:experience|work\s+history|employment|career|professional\s+experience)\b'],
            "education": [r'\b(?:education|academic|qualifications|degrees?)\b'],
            "skills": [r'\b(?:skills|competencies|technologies|proficiencies|technical\s+skills)\b'],
            "projects": [r'\b(?:projects|portfolio|work\s+samples)\b'],
            "certifications": [r'\b(?:certifications?|certificates?|licenses?|credentials?)\b'],
            "achievements": [r'\b(?:achievements?|awards?|honors?|recognition|accomplishments?)\b']
        }
    
    def analyze_resume(self, text: str, job_description: Optional[str] = None) -> Dict[str, Any]:
        """
        Comprehensive resume analysis.
        
        Args:
            text: Resume text content
            job_description: Optional job description for targeted analysis
            
        Returns:
            Detailed analysis results with scores and recommendations
        """
        if not text or not text.strip():
            return self._empty_analysis_result()
        
        try:
            # Preprocess text
            clean_text = self._preprocess_text(text)
            
            # Extract basic features
            features = self._extract_features(clean_text)
            
            # Calculate scores
            scores = self._calculate_scores(features, clean_text)
            
            # Generate insights
            insights = self._generate_insights(features, scores)
            
            # Job matching if provided
            job_match_score = 0
            if job_description:
                job_match_score = self._calculate_job_match(clean_text, job_description)
            
            # Combine results
            result = {
                **scores,
                **insights,
                "job_match_score": job_match_score if job_description else None,
                "analysis_timestamp": datetime.now().isoformat(),
                "analyzer_version": "2.0-Simple",
                "word_count": features["word_count"]
            }
            
            logger.info(f"Resume analysis completed: ATS Score = {result.get('ats_score', 0)}")
            return result
            
        except Exception as e:
            logger.error(f"Resume analysis failed: {e}")
            return self._error_analysis_result(str(e))
    
    def _preprocess_text(self, text: str) -> str:
        """Clean and preprocess resume text."""
        # Remove extra whitespace and normalize
        clean_text = re.sub(r'\s+', ' ', text.strip())
        
        # Remove email addresses and phone numbers for privacy
        clean_text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', '[EMAIL]', clean_text)
        clean_text = re.sub(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b', '[PHONE]', clean_text)
        
        # Normalize common variations
        clean_text = re.sub(r'\b(Javascript|JS)\b', 'JavaScript', clean_text, flags=re.IGNORECASE)
        clean_text = re.sub(r'\bNode\.?js\b', 'Node.js', clean_text, flags=re.IGNORECASE)
        clean_text = re.sub(r'\bReact\.?js\b', 'React', clean_text, flags=re.IGNORECASE)
        
        return clean_text
    
    def _extract_features(self, text: str) -> Dict[str, Any]:
        """Extract features from resume text."""
        text_lower = text.lower()
        
        # Basic text statistics
        words = text.split()
        sentences = self._split_sentences(text)
        
        features = {
            "word_count": len(words),
            "char_count": len(text),
            "sentence_count": len(sentences),
            "avg_sentence_length": len(words) / len(sentences) if sentences else 0,
        }
        
        # Extract skills
        features["skills"] = self._extract_skills(text_lower)
        
        # Extract experience
        features["experience"] = self._extract_experience(text_lower)
        
        # Extract education
        features["education"] = self._extract_education(text_lower)
        
        # Extract achievements/metrics
        features["metrics"] = self._extract_metrics(text_lower)
        
        # Extract sections
        features["sections"] = self._detect_sections(text_lower)
        
        # Extract action verbs
        features["action_verbs"] = self._count_action_verbs(text_lower)
        
        return features
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences."""
        try:
            from nltk.tokenize import sent_tokenize
            return sent_tokenize(text)
        except:
            # Fallback sentence splitting
            sentences = re.split(r'[.!?]+', text)
            return [s.strip() for s in sentences if s.strip()]
    
    def _extract_skills(self, text: str) -> Dict[str, Any]:
        """Extract skills from resume text."""
        found_skills = {"technical": [], "soft": [], "certifications": [], "business": []}
        skill_scores = {}
        
        for category, skill_data in self.skill_database.items():
            category_skills = []
            for skill in skill_data["keywords"]:
                if skill.lower() in text:
                    category_skills.append(skill)
                    skill_scores[skill] = 1.0
            
            # Map to simplified categories
            skill_category = skill_data["category"]
            if skill_category == "technical":
                found_skills["technical"].extend(category_skills)
            elif skill_category == "soft":
                found_skills["soft"].extend(category_skills)
            elif skill_category == "certification":
                found_skills["certifications"].extend(category_skills)
            elif skill_category == "business":
                found_skills["business"].extend(category_skills)
        
        # Remove duplicates
        for category in found_skills:
            found_skills[category] = list(set(found_skills[category]))
        
        return {
            "by_category": found_skills,
            "all_skills": [skill for skills in found_skills.values() for skill in skills],
            "skill_scores": skill_scores,
            "total_count": sum(len(skills) for skills in found_skills.values())
        }
    
    def _extract_experience(self, text: str) -> Dict[str, Any]:
        """Extract experience information."""
        # Extract years of experience
        years_found = []
        for pattern in self.experience_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            years_found.extend([int(y) for y in matches if y.isdigit()])
        
        max_years = max(years_found) if years_found else 0
        
        # Count action verbs
        action_count = self._count_action_verbs(text)
        
        # Look for leadership indicators
        leadership_keywords = ["led", "managed", "supervised", "directed", "coordinated", "mentored"]
        leadership_count = sum(1 for keyword in leadership_keywords if keyword in text)
        
        return {
            "years_experience": max_years,
            "action_verb_count": action_count,
            "leadership_indicators": leadership_count,
            "experience_score": min(100, (max_years * 5) + (action_count * 3) + (leadership_count * 5))
        }
    
    def _extract_education(self, text: str) -> Dict[str, Any]:
        """Extract education information."""
        education_level = "none"
        education_score = 0
        
        # Check education levels (highest first)
        for level, keywords in self.education_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    education_level = level
                    if level == "doctorate":
                        education_score = 100
                    elif level == "masters":
                        education_score = 85
                    elif level == "bachelors":
                        education_score = 70
                    elif level == "associates":
                        education_score = 50
                    elif level == "diploma":
                        education_score = 30
                    break
            if education_level != "none":
                break
        
        # Look for GPA
        gpa_matches = re.findall(r'gpa\s*:?\s*(\d+\.?\d*)', text, re.IGNORECASE)
        highest_gpa = max([float(gpa) for gpa in gpa_matches], default=0.0)
        
        return {
            "highest_level": education_level,
            "education_score": education_score,
            "gpa": highest_gpa
        }
    
    def _extract_metrics(self, text: str) -> Dict[str, Any]:
        """Extract quantifiable achievements."""
        all_metrics = []
        for pattern in self.metrics_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            all_metrics.extend(matches)
        
        return {
            "metrics_found": all_metrics,
            "metrics_count": len(all_metrics),
            "metrics_score": min(100, len(all_metrics) * 15)
        }
    
    def _detect_sections(self, text: str) -> Dict[str, bool]:
        """Detect resume sections."""
        detected_sections = {}
        
        for section, patterns in self.section_patterns.items():
            detected = False
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    detected = True
                    break
            detected_sections[section] = detected
        
        return detected_sections
    
    def _count_action_verbs(self, text: str) -> int:
        """Count action verbs in the resume."""
        count = 0
        for verb in self.action_verbs:
            if verb in text:
                count += 1
        return count
    
    def _calculate_scores(self, features: Dict[str, Any], text: str) -> Dict[str, Any]:
        """Calculate comprehensive scores."""
        
        # Skill score (40% weight)
        skill_count = features["skills"]["total_count"]
        skill_score = min(100, skill_count * 4)
        
        # Experience score (25% weight)
        experience_score = features["experience"]["experience_score"]
        
        # Education score (15% weight)
        education_score = features["education"]["education_score"]
        
        # Achievement/metrics score (10% weight)
        metrics_score = features["metrics"]["metrics_score"]
        
        # Structure score (10% weight)
        sections_count = sum(features["sections"].values())
        structure_score = (sections_count / len(features["sections"])) * 100
        
        # Calculate weighted ATS score
        ats_score = (
            skill_score * 0.40 +
            experience_score * 0.25 +
            education_score * 0.15 +
            metrics_score * 0.10 +
            structure_score * 0.10
        )
        
        # Overall score includes additional factors
        word_count = features["word_count"]
        length_bonus = 0
        if 300 <= word_count <= 800:
            length_bonus = 10
        elif word_count < 200:
            length_bonus = -10
        
        overall_score = min(100, max(0, ats_score + length_bonus))
        
        return {
            "ats_score": round(ats_score, 2),
            "overall_score": round(overall_score, 2),
            "skill_score": round(skill_score, 2),
            "experience_score": round(experience_score, 2),
            "education_score": round(education_score, 2),
            "metrics_score": round(metrics_score, 2),
            "structure_score": round(structure_score, 2),
            "length_score": self._calculate_length_score(word_count)
        }
    
    def _calculate_length_score(self, word_count: int) -> float:
        """Calculate score based on resume length."""
        if word_count < 100:
            return 30
        elif 300 <= word_count <= 800:
            return 100
        elif 200 <= word_count < 300:
            return 80
        elif 800 < word_count <= 1000:
            return 85
        else:
            return 60
    
    def _generate_insights(self, features: Dict[str, Any], scores: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights and recommendations."""
        
        strengths = []
        improvements = []
        missing_skills = []
        
        # Analyze strengths
        if features["skills"]["total_count"] >= 8:
            strengths.append(f"Strong skill set with {features['skills']['total_count']} identified skills")
        
        if features["experience"]["years_experience"] >= 5:
            strengths.append(f"Substantial experience with {features['experience']['years_experience']} years")
        
        if features["metrics"]["metrics_count"] >= 3:
            strengths.append("Includes quantified achievements and measurable results")
        
        if features["experience"]["action_verb_count"] >= 8:
            strengths.append("Strong use of action verbs showing proactive accomplishments")
        
        # Analyze areas for improvement
        if features["skills"]["total_count"] < 5:
            improvements.append("Add more relevant skills to improve ATS compatibility")
        
        if features["experience"]["action_verb_count"] < 5:
            improvements.append("Use more action verbs to describe accomplishments")
        
        if features["metrics"]["metrics_count"] < 2:
            improvements.append("Include more quantified achievements with specific numbers")
        
        if features["word_count"] < 300:
            improvements.append("Expand resume content - current length may be too brief")
        
        if not features["sections"]["summary"]:
            improvements.append("Add a professional summary or objective section")
        
        # Find missing high-value skills
        all_found_skills = [skill.lower() for skill in features["skills"]["all_skills"]]
        high_value_skills = [
            "Python", "JavaScript", "SQL", "AWS", "React", "Project Management",
            "Leadership", "Data Analysis", "Machine Learning", "Docker"
        ]
        
        for skill in high_value_skills:
            if skill.lower() not in all_found_skills:
                missing_skills.append(skill)
        
        return {
            "skills_found": features["skills"]["all_skills"],
            "missing_high_value_skills": missing_skills[:8],
            "strengths": strengths if strengths else ["Resume contains professional content"],
            "improvements": improvements if improvements else ["Resume shows good overall structure"],
            "suggestions": improvements,
            "sections_detected": features["sections"],
            "weighted_skill_score": scores["skill_score"]
        }
    
    def _calculate_job_match(self, resume_text: str, job_description: str) -> float:
        """Calculate match score between resume and job description."""
        try:
            # Simple keyword overlap calculation
            resume_words = set(resume_text.lower().split())
            job_words = set(job_description.lower().split())
            
            # Remove common words
            common_words = {"the", "and", "or", "but", "in", "on", "at", "to", "for", "of", "with", "by", "a", "an"}
            resume_words -= common_words
            job_words -= common_words
            
            # Calculate overlap
            overlap = resume_words.intersection(job_words)
            union = resume_words.union(job_words)
            
            if union:
                similarity = len(overlap) / len(union) * 100
                return min(100, max(0, similarity))
            
            return 0.0
        except Exception as e:
            logger.warning(f"Job matching failed: {e}")
            return 0.0
    
    def _empty_analysis_result(self) -> Dict[str, Any]:
        """Return empty analysis result."""
        return {
            "ats_score": 0,
            "overall_score": 0,
            "word_count": 0,
            "skills_found": [],
            "missing_high_value_skills": [],
            "strengths": [],
            "improvements": ["Resume text is empty or unreadable"],
            "suggestions": ["Please provide valid resume content"],
            "sections_detected": {},
            "analyzer_version": "2.0-Simple-Empty"
        }
    
    def _error_analysis_result(self, error_msg: str) -> Dict[str, Any]:
        """Return error analysis result."""
        return {
            "ats_score": 0,
            "overall_score": 0,
            "word_count": 0,
            "skills_found": [],
            "missing_high_value_skills": [],
            "strengths": [],
            "improvements": [f"Analysis failed: {error_msg}"],
            "suggestions": ["Please try again or contact support"],
            "sections_detected": {},
            "analyzer_version": "2.0-Simple-Error"
        }


# Global instance
_analyzer = None

def get_ats_analyzer() -> SimpleATSAnalyzer:
    """Get the global ATS analyzer instance."""
    global _analyzer
    if _analyzer is None:
        _analyzer = SimpleATSAnalyzer()
        logger.info("Simple ATS Analyzer instance created")
    return _analyzer


