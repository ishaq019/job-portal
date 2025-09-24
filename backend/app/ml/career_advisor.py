"""
Simple Career Advisor for compatibility
"""

import logging
from typing import Dict, List, Any

logger = logging.getLogger(__name__)

class SimpleCareerAdvisor:
    """
    Simple career advisor that provides career guidance based on keywords.
    """
    
    def __init__(self):
        """Initialize the career advisor."""
        
        # Career advice based on skill categories
        self.career_advice: Dict[str, List[str]] = {
            "programming": [
                "Consider pursuing software engineering or web development roles",
                "Look into full-stack development opportunities",
                "Explore backend or frontend specialization based on your interests"
            ],
            "data": [
                "Data analyst or data scientist roles would be a good fit",
                "Consider pursuing machine learning or AI-related positions",
                "Look into business intelligence or analytics roles"
            ],
            "cloud": [
                "Cloud engineer or DevOps roles are in high demand",
                "Consider cloud architecture or platform engineering positions",
                "Look into site reliability engineering (SRE) roles"
            ],
            "leadership": [
                "Management or team lead positions would suit your experience",
                "Consider project management or product management roles",
                "Look into technical leadership or architect positions"
            ]
        }
        
        # Skill categories for analysis
        self.skill_categories = {
            "programming": ["python", "javascript", "java", "react", "node.js", "sql", "html", "css"],
            "data": ["data analysis", "machine learning", "sql", "excel", "tableau", "power bi"],
            "cloud": ["aws", "azure", "gcp", "docker", "kubernetes", "devops"],
            "leadership": ["leadership", "management", "team lead", "project management", "mentoring"]
        }
    
    def provide_career_advice(self, resume_text: str) -> Dict[str, Any]:
        """
        Provide career advice based on resume analysis.
        """
        if not resume_text:
            return {
                "advice": ["Please provide your resume for personalized career advice"],
                "recommended_careers": [],
                "skill_gaps": [],
                "next_steps": []
            }
        
        # Analyze resume for skills
        resume_lower = resume_text.lower()
        found_keywords: Dict[str, List[str]] = {}
        
        for category, keywords in self.skill_categories.items():
            found_in_category: List[str] = []
            for keyword in keywords:
                if keyword in resume_lower:
                    found_in_category.append(keyword)
            found_keywords[category] = found_in_category
        
        # Generate advice based on strongest skill categories
        advice: List[str] = []
        recommended_careers: List[str] = []
        
        for category, keywords in found_keywords.items():
            if keywords and category in self.career_advice:
                advice.extend(self.career_advice[category])
                if category == "programming":
                    recommended_careers.extend(["Software Engineer", "Web Developer", "Full-Stack Developer"])
                elif category == "data":
                    recommended_careers.extend(["Data Analyst", "Data Scientist", "Business Intelligence Analyst"])
                elif category == "cloud":
                    recommended_careers.extend(["Cloud Engineer", "DevOps Engineer", "Site Reliability Engineer"])
                elif category == "leadership":
                    recommended_careers.extend(["Project Manager", "Team Lead", "Technical Manager"])
        
        # Find skill gaps
        all_skills = []
        for skills in self.skill_categories.values():
            all_skills.extend(skills)
        
        found_skills = []
        for skills in found_keywords.values():
            found_skills.extend(skills)
        
        skill_gaps = [skill for skill in all_skills if skill not in found_skills][:5]
        
        next_steps = [
            "Continue building your technical skills",
            "Consider obtaining relevant certifications",
            "Build a portfolio of projects to showcase your abilities",
            "Network with professionals in your field of interest"
        ]
        
        if not advice:
            advice = ["Develop a clear career focus by identifying your strongest interests and skills"]
        
        return {
            "advice": list(set(advice))[:5],  # Remove duplicates, limit to 5
            "recommended_careers": list(set(recommended_careers))[:5],
            "skill_gaps": skill_gaps,
            "next_steps": next_steps
        }


# Global instance
_career_advisor = None

def get_career_advisor() -> SimpleCareerAdvisor:
    """Get the global career advisor instance."""
    global _career_advisor
    if _career_advisor is None:
        _career_advisor = SimpleCareerAdvisor()
        logger.info("Simple career advisor initialized")
    return _career_advisor

