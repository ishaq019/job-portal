"""
Resume Screener System
Advanced candidate screening using basic ML techniques (simplified for compatibility)
"""

import logging
import json
from typing import Dict, List, Any, Optional, Tuple
import numpy as np
from datetime import datetime
import asyncio

# Basic ML imports
try:
    from sklearn.metrics.pairwise import cosine_similarity
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    from sklearn.feature_extraction.text import TfidfVectorizer
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

logger = logging.getLogger(__name__)

class BERTResumeScreener:
    """
    Resume screening system using basic ML techniques.
    Provides intelligent candidate ranking and matching.
    """
    
    def __init__(self):
        """Initialize the resume screener."""
        self.is_initialized = False
        self.screening_criteria = {}
        self.vectorizer = None
        
        # Initialize models
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize basic screening models."""
        try:
            logger.info("Initializing Resume Screener...")
            
            # Initialize TF-IDF vectorizer if available
            if SKLEARN_AVAILABLE:
                self.vectorizer = TfidfVectorizer(
                    max_features=5000,
                    stop_words='english',
                    ngram_range=(1, 2)
                )
            
            # Initialize screening criteria
            self._load_screening_criteria()
            
            self.is_initialized = True
            logger.info("Resume Screener initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Resume Screener: {e}")
            self.is_initialized = False
    
    def _load_screening_criteria(self):
        """Load screening criteria and job requirements templates."""
        self.screening_criteria = {
            "experience_levels": {
                "entry": {
                    "min_years": 0,
                    "max_years": 2,
                    "keywords": ["internship", "graduate", "entry level", "junior", "trainee"],
                    "skills_weight": 0.4,
                    "education_weight": 0.4,
                    "experience_weight": 0.2
                },
                "mid": {
                    "min_years": 2,
                    "max_years": 5,
                    "keywords": ["mid level", "experienced", "professional", "specialist"],
                    "skills_weight": 0.5,
                    "education_weight": 0.2,
                    "experience_weight": 0.3
                },
                "senior": {
                    "min_years": 5,
                    "max_years": 10,
                    "keywords": ["senior", "lead", "principal", "architect", "expert"],
                    "skills_weight": 0.4,
                    "education_weight": 0.1,
                    "experience_weight": 0.5
                },
                "executive": {
                    "min_years": 10,
                    "max_years": 999,
                    "keywords": ["director", "manager", "head", "chief", "vp", "executive"],
                    "skills_weight": 0.3,
                    "education_weight": 0.1,
                    "experience_weight": 0.6
                }
            },
            
            "skill_categories": {
                "technical": [
                    "programming", "software development", "web development", "mobile development",
                    "data science", "machine learning", "artificial intelligence", "cloud computing",
                    "devops", "cybersecurity", "database", "system administration"
                ],
                "management": [
                    "project management", "team leadership", "people management", "strategic planning",
                    "business analysis", "product management", "operations management"
                ],
                "design": [
                    "ui/ux design", "graphic design", "product design", "web design",
                    "user experience", "user interface", "visual design"
                ],
                "marketing": [
                    "digital marketing", "content marketing", "social media", "seo", "sem",
                    "brand management", "market research", "email marketing"
                ]
            },
            
            "education_levels": {
                "high_school": {"weight": 1.0, "keywords": ["high school", "secondary", "diploma"]},
                "associates": {"weight": 1.2, "keywords": ["associate", "aa", "as"]},
                "bachelors": {"weight": 1.5, "keywords": ["bachelor", "ba", "bs", "bsc", "beng"]},
                "masters": {"weight": 1.8, "keywords": ["master", "ma", "ms", "msc", "mba", "meng"]},
                "doctorate": {"weight": 2.0, "keywords": ["phd", "doctorate", "doctoral"]}
            }
        }
    
    async def screen_resumes(self, resumes: List[Dict[str, Any]], job_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Screen multiple resumes against job requirements.
        
        Args:
            resumes: List of resume data with text content
            job_requirements: Job requirements and criteria
            
        Returns:
            Ranked list of candidates with screening scores
        """
        if not self.is_initialized:
            logger.warning("Screener not initialized, using fallback screening")
            return self._fallback_screening(resumes, job_requirements)
        
        try:
            logger.info(f"Screening {len(resumes)} resumes against job requirements")
            
            # Extract job requirements embedding
            job_embedding = await self._get_job_embedding(job_requirements)
            
            # Screen each resume
            screened_candidates = []
            for i, resume in enumerate(resumes):
                try:
                    screening_result = await self._screen_single_resume(
                        resume, job_requirements, job_embedding
                    )
                    screening_result['resume_index'] = i
                    screened_candidates.append(screening_result)
                except Exception as e:
                    logger.error(f"Failed to screen resume {i}: {e}")
                    # Add with low score
                    screened_candidates.append({
                        'resume_index': i,
                        'overall_score': 0,
                        'screening_failed': True,
                        'error': str(e),
                        **resume
                    })
            
            # Rank candidates by overall score
            ranked_candidates = sorted(
                screened_candidates, 
                key=lambda x: x.get('overall_score', 0), 
                reverse=True
            )
            
            logger.info(f"Screening completed. Top candidate score: {ranked_candidates[0].get('overall_score', 0) if ranked_candidates else 0}")
            return ranked_candidates
            
        except Exception as e:
            logger.error(f"Resume screening failed: {e}")
            return self._fallback_screening(resumes, job_requirements)
    
    async def _get_job_embedding(self, job_requirements: Dict[str, Any]) -> np.ndarray:
        """Get semantic embedding for job requirements."""
        # Combine all job requirement text
        job_text = " ".join([
            job_requirements.get('title', ''),
            job_requirements.get('description', ''),
            job_requirements.get('requirements', ''),
            " ".join(job_requirements.get('skills_required', []))
        ])
        
        # Get embedding
        embedding = self.models['sentence_transformer'].encode([job_text])[0]
        return embedding
    
    async def _screen_single_resume(self, resume: Dict[str, Any], job_requirements: Dict[str, Any], job_embedding: np.ndarray) -> Dict[str, Any]:
        """Screen a single resume against job requirements."""
        
        resume_text = resume.get('extracted_text', '') or resume.get('text', '')
        if not resume_text:
            return {
                'overall_score': 0,
                'error': 'No resume text available',
                **resume
            }
        
        # Get resume embedding
        resume_embedding = self.models['sentence_transformer'].encode([resume_text])[0]
        
        # Calculate semantic similarity
        semantic_similarity = cosine_similarity([resume_embedding], [job_embedding])[0][0]
        
        # Extract specific screening metrics
        screening_metrics = await self._extract_screening_metrics(resume_text, job_requirements)
        
        # Calculate component scores
        scores = self._calculate_screening_scores(screening_metrics, job_requirements, semantic_similarity)
        
        # Generate screening insights
        insights = self._generate_screening_insights(screening_metrics, scores, job_requirements)
        
        return {
            'overall_score': scores['overall_score'],
            'component_scores': scores,
            'screening_metrics': screening_metrics,
            'insights': insights,
            'semantic_similarity': float(semantic_similarity),
            'recommendation': self._get_screening_recommendation(scores['overall_score']),
            **resume
        }
    
    async def _extract_screening_metrics(self, resume_text: str, job_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Extract specific metrics for screening."""
        
        metrics = {}
        
        # Extract experience information using QA model
        experience_questions = [
            "How many years of experience does this person have?",
            "What is their current job title?",
            "What companies have they worked for?"
        ]
        
        experience_info = {}
        for question in experience_questions:
            try:
                answer = self.models['qa'](question=question, context=resume_text[:1000])
                if answer['score'] > 0.3:  # Confidence threshold
                    experience_info[question] = answer['answer']
            except Exception as e:
                logger.debug(f"QA failed for question '{question}': {e}")
        
        metrics['experience_info'] = experience_info
        
        # Extract skills using zero-shot classification
        required_skills = job_requirements.get('skills_required', [])
        if required_skills:
            try:
                skill_classification = self.models['classifier'](
                    resume_text[:1000], 
                    required_skills
                )
                
                # Extract skills with high confidence
                found_skills = []
                skill_scores = {}
                for label, score in zip(skill_classification['labels'], skill_classification['scores']):
                    if score > 0.3:  # Confidence threshold
                        found_skills.append(label)
                        skill_scores[label] = score
                
                metrics['skills'] = {
                    'found_skills': found_skills,
                    'skill_scores': skill_scores,
                    'skill_match_ratio': len(found_skills) / len(required_skills) if required_skills else 0
                }
            except Exception as e:
                logger.debug(f"Skill classification failed: {e}")
                metrics['skills'] = {'found_skills': [], 'skill_scores': {}, 'skill_match_ratio': 0}
        
        # Extract education level
        education_level = self._extract_education_level(resume_text)
        metrics['education'] = education_level
        
        # Extract experience level
        experience_level = self._extract_experience_level(resume_text)
        metrics['experience_level'] = experience_level
        
        # Extract location information
        location_info = self._extract_location_info(resume_text)
        metrics['location'] = location_info
        
        return metrics
    
    def _extract_education_level(self, text: str) -> Dict[str, Any]:
        """Extract education level from resume text."""
        education_info = {
            'highest_level': 'high_school',
            'institutions': [],
            'degrees': [],
            'score': 1.0
        }
        
        text_lower = text.lower()
        
        # Check for education levels (highest first)
        for level, data in reversed(list(self.screening_criteria['education_levels'].items())):
            for keyword in data['keywords']:
                if keyword in text_lower:
                    education_info['highest_level'] = level
                    education_info['score'] = data['weight']
                    return education_info
        
        return education_info
    
    def _extract_experience_level(self, text: str) -> Dict[str, Any]:
        """Extract experience level from resume text."""
        text_lower = text.lower()
        
        # Extract years of experience
        import re
        years_patterns = [
            r'(\d+)[\+\s]*(?:years?|yrs?)\s+(?:of\s+)?experience',
            r'experience[:\s]+(\d+)[\+\s]*(?:years?|yrs?)',
        ]
        
        years_found = []
        for pattern in years_patterns:
            matches = re.findall(pattern, text_lower)
            years_found.extend([int(y) for y in matches])
        
        max_years = max(years_found) if years_found else 0
        
        # Determine experience level
        experience_level = 'entry'
        for level, criteria in self.screening_criteria['experience_levels'].items():
            if criteria['min_years'] <= max_years <= criteria['max_years']:
                experience_level = level
                break
        
        return {
            'level': experience_level,
            'years': max_years,
            'keywords_found': [kw for kw in self.screening_criteria['experience_levels'][experience_level]['keywords'] if kw in text_lower]
        }
    
    def _extract_location_info(self, text: str) -> Dict[str, Any]:
        """Extract location information from resume."""
        # Simple location extraction (could be enhanced with NER)
        import re
        
        location_patterns = [
            r'(?:location|address)[:\s]+([^\n]+)',
            r'([A-Za-z\s]+,\s*[A-Z]{2})',  # City, State
            r'([A-Za-z\s]+,\s*[A-Za-z\s]+,\s*[A-Z]{2,3})',  # City, State, Country
        ]
        
        locations_found = []
        for pattern in location_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            locations_found.extend(matches)
        
        return {
            'locations_found': locations_found[:3],  # Top 3 locations
            'location_flexible': any(word in text.lower() for word in ['remote', 'flexible', 'relocate', 'travel'])
        }
    
    def _calculate_screening_scores(self, metrics: Dict[str, Any], job_requirements: Dict[str, Any], semantic_similarity: float) -> Dict[str, Any]:
        """Calculate comprehensive screening scores."""
        
        # Get experience level criteria
        experience_level = metrics.get('experience_level', {}).get('level', 'entry')
        level_criteria = self.screening_criteria['experience_levels'].get(experience_level, self.screening_criteria['experience_levels']['entry'])
        
        # Skills score
        skill_match_ratio = metrics.get('skills', {}).get('skill_match_ratio', 0)
        skills_score = min(100, skill_match_ratio * 100)
        
        # Experience score
        years_experience = metrics.get('experience_level', {}).get('years', 0)
        required_years = job_requirements.get('experience_years', 2)
        experience_score = min(100, (years_experience / max(required_years, 1)) * 100)
        
        # Education score
        education_weight = metrics.get('education', {}).get('score', 1.0)
        education_score = min(100, education_weight * 50)
        
        # Semantic similarity score
        semantic_score = semantic_similarity * 100
        
        # Location score (if job has location requirements)
        location_score = 100  # Default to 100 if no location requirements
        job_location = job_requirements.get('location', '')
        if job_location and job_location.lower() != 'remote':
            candidate_locations = metrics.get('location', {}).get('locations_found', [])
            location_flexible = metrics.get('location', {}).get('location_flexible', False)
            
            if location_flexible:
                location_score = 90
            elif any(job_location.lower() in loc.lower() for loc in candidate_locations):
                location_score = 100
            else:
                location_score = 30
        
        # Calculate weighted overall score
        overall_score = (
            skills_score * level_criteria['skills_weight'] +
            experience_score * level_criteria['experience_weight'] +
            education_score * level_criteria['education_weight'] +
            semantic_score * 0.2 +
            location_score * 0.1
        ) / (level_criteria['skills_weight'] + level_criteria['experience_weight'] + level_criteria['education_weight'] + 0.2 + 0.1)
        
        return {
            'overall_score': round(overall_score, 2),
            'skills_score': round(skills_score, 2),
            'experience_score': round(experience_score, 2),
            'education_score': round(education_score, 2),
            'semantic_score': round(semantic_score, 2),
            'location_score': round(location_score, 2)
        }
    
    def _generate_screening_insights(self, metrics: Dict[str, Any], scores: Dict[str, Any], job_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights for the screening results."""
        
        strengths = []
        concerns = []
        recommendations = []
        
        # Analyze skills
        found_skills = metrics.get('skills', {}).get('found_skills', [])
        required_skills = job_requirements.get('skills_required', [])
        
        if len(found_skills) >= len(required_skills) * 0.8:
            strengths.append(f"Strong skill match: {len(found_skills)}/{len(required_skills)} required skills found")
        elif len(found_skills) >= len(required_skills) * 0.5:
            strengths.append(f"Good skill match: {len(found_skills)}/{len(required_skills)} required skills found")
        else:
            concerns.append(f"Limited skill match: only {len(found_skills)}/{len(required_skills)} required skills found")
        
        # Analyze experience
        years_exp = metrics.get('experience_level', {}).get('years', 0)
        required_years = job_requirements.get('experience_years', 2)
        
        if years_exp >= required_years:
            strengths.append(f"Meets experience requirement: {years_exp} years (required: {required_years})")
        else:
            concerns.append(f"Below experience requirement: {years_exp} years (required: {required_years})")
        
        # Analyze education
        education_level = metrics.get('education', {}).get('highest_level', 'high_school')
        required_education = job_requirements.get('education_level', 'bachelors')
        
        education_hierarchy = ['high_school', 'associates', 'bachelors', 'masters', 'doctorate']
        if education_hierarchy.index(education_level) >= education_hierarchy.index(required_education):
            strengths.append(f"Meets education requirement: {education_level}")
        else:
            concerns.append(f"Below education requirement: {education_level} (required: {required_education})")
        
        # Generate recommendations
        if scores['overall_score'] >= 80:
            recommendations.append("Highly recommended candidate - schedule interview")
        elif scores['overall_score'] >= 60:
            recommendations.append("Good candidate - consider for next round")
        elif scores['overall_score'] >= 40:
            recommendations.append("Potential candidate - review manually")
        else:
            recommendations.append("Not recommended - significant gaps in requirements")
        
        return {
            'strengths': strengths,
            'concerns': concerns,
            'recommendations': recommendations,
            'skill_gaps': [skill for skill in required_skills if skill not in found_skills]
        }
    
    def _get_screening_recommendation(self, overall_score: float) -> str:
        """Get screening recommendation based on overall score."""
        if overall_score >= 80:
            return "HIGHLY_RECOMMENDED"
        elif overall_score >= 60:
            return "RECOMMENDED"
        elif overall_score >= 40:
            return "CONSIDER"
        else:
            return "NOT_RECOMMENDED"
    
    def _fallback_screening(self, resumes: List[Dict[str, Any]], job_requirements: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fallback screening method when BERT models are unavailable."""
        logger.warning("Using fallback screening method")
        
        screened_candidates = []
        required_skills = job_requirements.get('skills_required', [])
        
        for i, resume in enumerate(resumes):
            text = resume.get('extracted_text', '') or resume.get('text', '')
            if not text:
                screened_candidates.append({
                    'resume_index': i,
                    'overall_score': 0,
                    'fallback_screening': True,
                    **resume
                })
                continue
            
            # Simple keyword matching
            text_lower = text.lower()
            skill_matches = sum(1 for skill in required_skills if skill.lower() in text_lower)
            skill_score = (skill_matches / len(required_skills)) * 100 if required_skills else 50
            
            # Simple experience extraction
            import re
            years_matches = re.findall(r'(\d+)[\+\s]*(?:years?|yrs?)\s+(?:of\s+)?experience', text_lower)
            max_years = max([int(y) for y in years_matches], default=0)
            
            overall_score = (skill_score * 0.6) + (min(100, max_years * 10) * 0.4)
            
            screened_candidates.append({
                'resume_index': i,
                'overall_score': round(overall_score, 2),
                'component_scores': {
                    'skills_score': skill_score,
                    'experience_score': min(100, max_years * 10)
                },
                'fallback_screening': True,
                'recommendation': self._get_screening_recommendation(overall_score),
                **resume
            })
        
        return sorted(screened_candidates, key=lambda x: x['overall_score'], reverse=True)
    
    def cluster_candidates(self, candidates: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Cluster candidates based on their profiles."""
        if not self.is_initialized or len(candidates) < 3:
            return {"clusters": [], "message": "Insufficient data for clustering"}
        
        try:
            # Extract features for clustering
            features = []
            for candidate in candidates:
                scores = candidate.get('component_scores', {})
                feature_vector = [
                    scores.get('skills_score', 0),
                    scores.get('experience_score', 0),
                    scores.get('education_score', 0),
                    scores.get('semantic_score', 0)
                ]
                features.append(feature_vector)
            
            # Normalize features
            scaler = StandardScaler()
            features_normalized = scaler.fit_transform(features)
            
            # Perform clustering
            n_clusters = min(3, len(candidates))
            kmeans = KMeans(n_clusters=n_clusters, random_state=42)
            cluster_labels = kmeans.fit_predict(features_normalized)
            
            # Group candidates by cluster
            clusters = {}
            for i, label in enumerate(cluster_labels):
                if label not in clusters:
                    clusters[label] = []
                clusters[label].append({
                    'candidate_index': i,
                    'candidate': candidates[i]
                })
            
            # Generate cluster descriptions
            cluster_descriptions = {}
            for label, cluster_candidates in clusters.items():
                avg_scores = {}
                for score_type in ['skills_score', 'experience_score', 'education_score']:
                    scores = [c['candidate'].get('component_scores', {}).get(score_type, 0) 
                             for c in cluster_candidates]
                    avg_scores[score_type] = np.mean(scores) if scores else 0
                
                # Describe cluster based on highest average score
                max_score_type = max(avg_scores, key=avg_scores.get)
                cluster_descriptions[label] = {
                    'description': f"High {max_score_type.replace('_score', '')} candidates",
                    'average_scores': avg_scores,
                    'size': len(cluster_candidates)
                }
            
            return {
                'clusters': [
                    {
                        'label': label,
                        'description': cluster_descriptions[label],
                        'candidates': cluster_candidates
                    }
                    for label, cluster_candidates in clusters.items()
                ],
                'total_candidates': len(candidates),
                'n_clusters': n_clusters
            }
            
        except Exception as e:
            logger.error(f"Candidate clustering failed: {e}")
            return {"clusters": [], "error": str(e)}


# Global instance
_screener = None

def get_resume_screener() -> BERTResumeScreener:
    """Get the global resume screener instance."""
    global _screener
    if _screener is None:
        _screener = BERTResumeScreener()
        logger.info("BERT Resume Screener instance created")
    return _screener
