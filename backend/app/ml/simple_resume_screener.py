"""
Simplified Resume Screener System
Works with basic dependencies and provides intelligent screening
"""

import logging
import json
from typing import Dict, List, Any, Optional, Tuple
import re
from datetime import datetime
import asyncio

logger = logging.getLogger(__name__)

class SimpleResumeScreener:
    """
    Simplified resume screening system using advanced text analysis.
    Provides intelligent candidate ranking without heavy ML dependencies.
    """
    
    def __init__(self):
        """Initialize the simplified screener."""
        self.is_initialized = False
        self.screening_criteria = {}
        
        # Initialize system
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize screening system."""
        try:
            logger.info("Initializing Simple Resume Screener...")
            
            # Load screening criteria
            self._load_screening_criteria()
            
            self.is_initialized = True
            logger.info("Simple Resume Screener initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Simple Resume Screener: {e}")
            self.is_initialized = False
    
    def _load_screening_criteria(self):
        """Load screening criteria and job requirements templates."""
        self.screening_criteria = {
            "experience_levels": {
                "entry": {
                    "min_years": 0,
                    "max_years": 2,
                    "keywords": ["internship", "graduate", "entry level", "junior", "trainee", "new grad"],
                    "skills_weight": 0.4,
                    "education_weight": 0.4,
                    "experience_weight": 0.2
                },
                "mid": {
                    "min_years": 2,
                    "max_years": 5,
                    "keywords": ["mid level", "experienced", "professional", "specialist", "analyst"],
                    "skills_weight": 0.5,
                    "education_weight": 0.2,
                    "experience_weight": 0.3
                },
                "senior": {
                    "min_years": 5,
                    "max_years": 10,
                    "keywords": ["senior", "lead", "principal", "architect", "expert", "manager"],
                    "skills_weight": 0.4,
                    "education_weight": 0.1,
                    "experience_weight": 0.5
                },
                "executive": {
                    "min_years": 10,
                    "max_years": 999,
                    "keywords": ["director", "vp", "vice president", "head", "chief", "executive"],
                    "skills_weight": 0.3,
                    "education_weight": 0.1,
                    "experience_weight": 0.6
                }
            },
            
            "skill_categories": {
                "technical": [
                    "programming", "software development", "web development", "mobile development",
                    "data science", "machine learning", "artificial intelligence", "cloud computing",
                    "devops", "cybersecurity", "database", "system administration", "networking"
                ],
                "management": [
                    "project management", "team leadership", "people management", "strategic planning",
                    "business analysis", "product management", "operations management", "agile", "scrum"
                ],
                "design": [
                    "ui/ux design", "graphic design", "product design", "web design",
                    "user experience", "user interface", "visual design", "prototyping"
                ],
                "marketing": [
                    "digital marketing", "content marketing", "social media", "seo", "sem",
                    "brand management", "market research", "email marketing", "analytics"
                ],
                "finance": [
                    "financial analysis", "accounting", "budgeting", "forecasting",
                    "investment", "risk management", "compliance", "audit"
                ]
            },
            
            "education_levels": {
                "high_school": {"weight": 1.0, "keywords": ["high school", "secondary", "diploma"]},
                "associates": {"weight": 1.2, "keywords": ["associate", "aa", "as"]},
                "bachelors": {"weight": 1.5, "keywords": ["bachelor", "ba", "bs", "bsc", "beng"]},
                "masters": {"weight": 1.8, "keywords": ["master", "ma", "ms", "msc", "mba", "meng"]},
                "doctorate": {"weight": 2.0, "keywords": ["phd", "ph.d", "doctorate", "doctoral"]}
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
        try:
            logger.info(f"Screening {len(resumes)} resumes against job requirements")
            
            # Screen each resume
            screened_candidates = []
            for i, resume in enumerate(resumes):
                try:
                    screening_result = await self._screen_single_resume(
                        resume, job_requirements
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
    
    async def _screen_single_resume(self, resume: Dict[str, Any], job_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Screen a single resume against job requirements."""
        
        resume_text = resume.get('extracted_text', '') or resume.get('text', '')
        if not resume_text:
            return {
                'overall_score': 0,
                'error': 'No resume text available',
                **resume
            }
        
        # Extract screening metrics
        screening_metrics = await self._extract_screening_metrics(resume_text, job_requirements)
        
        # Calculate component scores
        scores = self._calculate_screening_scores(screening_metrics, job_requirements)
        
        # Generate screening insights
        insights = self._generate_screening_insights(screening_metrics, scores, job_requirements)
        
        return {
            'overall_score': scores['overall_score'],
            'component_scores': scores,
            'screening_metrics': screening_metrics,
            'insights': insights,
            'recommendation': self._get_screening_recommendation(scores['overall_score']),
            **resume
        }
    
    async def _extract_screening_metrics(self, resume_text: str, job_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Extract specific metrics for screening."""
        
        metrics = {}
        text_lower = resume_text.lower()
        
        # Extract experience information
        experience_info = self._extract_experience_info(text_lower)
        metrics['experience_info'] = experience_info
        
        # Extract skills
        required_skills = job_requirements.get('skills_required', [])
        skills_info = self._extract_skills_info(text_lower, required_skills)
        metrics['skills'] = skills_info
        
        # Extract education level
        education_level = self._extract_education_level(text_lower)
        metrics['education'] = education_level
        
        # Extract experience level
        experience_level = self._extract_experience_level(text_lower)
        metrics['experience_level'] = experience_level
        
        # Extract location information
        location_info = self._extract_location_info(text_lower)
        metrics['location'] = location_info
        
        return metrics
    
    def _extract_experience_info(self, text: str) -> Dict[str, Any]:
        """Extract experience information using pattern matching."""
        
        # Extract years of experience
        experience_patterns = [
            r'(\d+)[\+\s]*(?:years?|yrs?)\s+(?:of\s+)?experience',
            r'experience[:\s]+(\d+)[\+\s]*(?:years?|yrs?)',
            r'(\d+)[\+\s]*(?:years?|yrs?)\s+(?:in|with|using)'
        ]
        
        years_found = []
        for pattern in experience_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            years_found.extend([int(y) for y in matches if y.isdigit()])
        
        max_years = max(years_found) if years_found else 0
        
        # Extract job titles
        job_title_patterns = [
            r'(?:^|\n)\s*([A-Z][A-Za-z\s&]+(?:Engineer|Developer|Manager|Analyst|Specialist|Coordinator|Director|Lead|Senior|Junior))',
            r'(?:title|position|role)[:\s]+([A-Za-z\s&]+)',
        ]
        
        job_titles = []
        for pattern in job_title_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE | re.MULTILINE)
            job_titles.extend([title.strip() for title in matches if len(title.strip()) > 3])
        
        return {
            "years_experience": max_years,
            "job_titles": list(set(job_titles))[:5],  # Top 5 unique titles
            "has_leadership": any(word in text for word in ["led", "managed", "supervised", "directed"])
        }
    
    def _extract_skills_info(self, text: str, required_skills: List[str]) -> Dict[str, Any]:
        """Extract skills information."""
        
        found_skills = []
        skill_scores = {}
        
        # Check for required skills
        for skill in required_skills:
            if skill.lower() in text:
                found_skills.append(skill)
                skill_scores[skill] = 1.0
        
        # Check for related skills in categories
        all_skills = []
        for category, skills in self.screening_criteria["skill_categories"].items():
            for skill in skills:
                if skill.lower() in text:
                    all_skills.append(skill)
        
        skill_match_ratio = len(found_skills) / len(required_skills) if required_skills else 0
        
        return {
            'found_skills': found_skills,
            'all_skills': list(set(all_skills)),
            'skill_scores': skill_scores,
            'skill_match_ratio': skill_match_ratio,
            'required_skills_count': len(required_skills),
            'found_required_count': len(found_skills)
        }
    
    def _extract_education_level(self, text: str) -> Dict[str, Any]:
        """Extract education level from resume text."""
        education_info = {
            'highest_level': 'high_school',
            'institutions': [],
            'degrees': [],
            'score': 1.0
        }
        
        # Check for education levels (highest first)
        for level, data in reversed(list(self.screening_criteria['education_levels'].items())):
            for keyword in data['keywords']:
                if keyword in text:
                    education_info['highest_level'] = level
                    education_info['score'] = data['weight']
                    return education_info
        
        return education_info
    
    def _extract_experience_level(self, text: str) -> Dict[str, Any]:
        """Extract experience level from resume text."""
        
        # Extract years of experience
        years_patterns = [
            r'(\d+)[\+\s]*(?:years?|yrs?)\s+(?:of\s+)?experience',
            r'experience[:\s]+(\d+)[\+\s]*(?:years?|yrs?)',
        ]
        
        years_found = []
        for pattern in years_patterns:
            matches = re.findall(pattern, text)
            years_found.extend([int(y) for y in matches if y.isdigit()])
        
        max_years = max(years_found) if years_found else 0
        
        # Determine experience level
        experience_level = 'entry'
        for level, criteria in self.screening_criteria['experience_levels'].items():
            if criteria['min_years'] <= max_years <= criteria['max_years']:
                experience_level = level
                break
        
        # Check for level keywords
        keywords_found = []
        for level, criteria in self.screening_criteria['experience_levels'].items():
            for keyword in criteria['keywords']:
                if keyword in text:
                    keywords_found.append(keyword)
        
        return {
            'level': experience_level,
            'years': max_years,
            'keywords_found': keywords_found
        }
    
    def _extract_location_info(self, text: str) -> Dict[str, Any]:
        """Extract location information from resume."""
        
        location_patterns = [
            r'(?:location|address|based in)[:\s]+([^\n]+)',
            r'([A-Za-z\s]+,\s*[A-Z]{2})',  # City, State
            r'([A-Za-z\s]+,\s*[A-Za-z\s]+)',  # City, Country
        ]
        
        locations_found = []
        for pattern in location_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            locations_found.extend([loc.strip() for loc in matches if len(loc.strip()) > 2])
        
        # Check for remote/flexible keywords
        remote_keywords = ['remote', 'flexible', 'relocate', 'travel', 'work from home', 'wfh']
        location_flexible = any(keyword in text for keyword in remote_keywords)
        
        return {
            'locations_found': list(set(locations_found))[:3],  # Top 3 unique locations
            'location_flexible': location_flexible
        }
    
    def _calculate_screening_scores(self, metrics: Dict[str, Any], job_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive screening scores."""
        
        # Get experience level criteria
        experience_level = metrics.get('experience_level', {}).get('level', 'entry')
        level_criteria = self.screening_criteria['experience_levels'].get(
            experience_level, 
            self.screening_criteria['experience_levels']['entry']
        )
        
        # Skills score
        skill_match_ratio = metrics.get('skills', {}).get('skill_match_ratio', 0)
        skills_score = min(100, skill_match_ratio * 100)
        
        # Experience score
        years_experience = metrics.get('experience_level', {}).get('years', 0)
        required_years = job_requirements.get('experience_years', 2)
        if required_years > 0:
            experience_score = min(100, (years_experience / required_years) * 100)
        else:
            experience_score = 50  # Default score if no requirement
        
        # Education score
        education_weight = metrics.get('education', {}).get('score', 1.0)
        education_score = min(100, education_weight * 50)
        
        # Location score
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
        weights_sum = (level_criteria['skills_weight'] + level_criteria['experience_weight'] + 
                      level_criteria['education_weight'] + 0.1)
        
        overall_score = (
            skills_score * level_criteria['skills_weight'] +
            experience_score * level_criteria['experience_weight'] +
            education_score * level_criteria['education_weight'] +
            location_score * 0.1
        ) / weights_sum
        
        return {
            'overall_score': round(overall_score, 2),
            'skills_score': round(skills_score, 2),
            'experience_score': round(experience_score, 2),
            'education_score': round(education_score, 2),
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
        try:
            if education_hierarchy.index(education_level) >= education_hierarchy.index(required_education):
                strengths.append(f"Meets education requirement: {education_level}")
            else:
                concerns.append(f"Below education requirement: {education_level} (required: {required_education})")
        except ValueError:
            # If education level not in hierarchy, treat as concern
            concerns.append(f"Education level unclear: {education_level}")
        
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
        """Fallback screening method when main screening fails."""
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
        """Simple candidate clustering based on scores."""
        if len(candidates) < 3:
            return {"clusters": [], "message": "Insufficient data for clustering"}
        
        try:
            # Simple clustering based on score ranges
            clusters = {
                "high_performers": [],
                "good_candidates": [],
                "potential_candidates": []
            }
            
            for candidate in candidates:
                score = candidate.get('overall_score', 0)
                if score >= 75:
                    clusters["high_performers"].append(candidate)
                elif score >= 50:
                    clusters["good_candidates"].append(candidate)
                else:
                    clusters["potential_candidates"].append(candidate)
            
            # Format clusters for response
            formatted_clusters = []
            for i, (cluster_name, cluster_candidates) in enumerate(clusters.items()):
                if cluster_candidates:  # Only include non-empty clusters
                    formatted_clusters.append({
                        'label': i,
                        'description': {
                            'description': cluster_name.replace('_', ' ').title(),
                            'size': len(cluster_candidates),
                            'average_scores': {
                                'overall_score': sum(c.get('overall_score', 0) for c in cluster_candidates) / len(cluster_candidates)
                            }
                        },
                        'candidates': [{'candidate_index': j, 'candidate': c} for j, c in enumerate(cluster_candidates)]
                    })
            
            return {
                'clusters': formatted_clusters,
                'total_candidates': len(candidates),
                'n_clusters': len(formatted_clusters)
            }
            
        except Exception as e:
            logger.error(f"Candidate clustering failed: {e}")
            return {"clusters": [], "error": str(e)}


# Global instance
_screener = None

def get_resume_screener() -> SimpleResumeScreener:
    """Get the global resume screener instance."""
    global _screener
    if _screener is None:
        _screener = SimpleResumeScreener()
        logger.info("Simple Resume Screener instance created")
    return _screener


