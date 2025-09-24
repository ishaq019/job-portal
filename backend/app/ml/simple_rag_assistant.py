"""
Simplified RAG Assistant System
Works with basic dependencies and provides intelligent career guidance
"""

import logging
import json
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import re
from collections import defaultdict

logger = logging.getLogger(__name__)

class SimpleRAGAssistant:
    """
    Simplified RAG-based Career Assistant providing intelligent career guidance,
    resume improvement suggestions, and job search assistance using basic NLP.
    """
    
    def __init__(self):
        """Initialize the simplified RAG assistant system."""
        self.is_initialized = False
        self.knowledge_base = {}
        self.conversation_history = {}
        
        # Initialize system
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize RAG system components."""
        try:
            logger.info("Initializing Simple RAG Career Assistant...")
            
            # Load knowledge base
            self._load_knowledge_base()
            
            # Initialize response templates
            self._load_response_templates()
            
            self.is_initialized = True
            logger.info("Simple RAG Career Assistant initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Simple RAG Career Assistant: {e}")
            self.is_initialized = False
    
    def _load_knowledge_base(self):
        """Load career guidance knowledge base."""
        
        self.knowledge_base = {
            "resume_writing": {
                "content": {
                    "basics": "A good resume should be concise (1-2 pages), include contact information, professional summary, work experience with quantifiable achievements, education, and relevant skills. Use action verbs and tailor it to each job application.",
                    "ats_optimization": "ATS optimization requires using relevant keywords from job descriptions, standard section headings, simple formatting, and avoiding graphics or complex layouts. Include both hard and soft skills mentioned in job postings.",
                    "sections": "Essential resume sections include: Contact Information, Professional Summary, Work Experience, Education, Skills, and optionally Projects, Certifications, and Achievements.",
                    "formatting": "Use standard fonts (Arial, Calibri, Times New Roman), consistent formatting, bullet points, and clear section headings. Avoid tables, graphics, and complex layouts that ATS systems can't read.",
                    "keywords": "Include industry-specific keywords, technical skills, and action verbs. Match keywords from the job description but don't keyword stuff. Focus on relevant skills and experiences."
                },
                "keywords": ["resume", "cv", "application", "format", "ats", "optimize", "improve", "review"]
            },
            
            "interview_preparation": {
                "content": {
                    "basics": "Interview preparation involves researching the company, practicing common questions (behavioral, technical, situational), preparing questions to ask, and following the STAR method (Situation, Task, Action, Result) for behavioral questions.",
                    "behavioral": "Use the STAR method: Situation (context), Task (what needed to be done), Action (what you did), Result (outcome). Prepare 5-7 STAR stories covering different scenarios like leadership, problem-solving, teamwork, and conflict resolution.",
                    "technical": "For technical interviews, review fundamentals, practice coding problems, understand the role requirements, prepare project examples, and be ready to explain your problem-solving process.",
                    "questions_to_ask": "Ask about team structure, growth opportunities, company culture, challenges facing the team, success metrics, and next steps in the process."
                },
                "keywords": ["interview", "preparation", "questions", "behavioral", "technical", "star", "practice"]
            },
            
            "career_guidance": {
                "content": {
                    "career_change": "When changing careers, focus on transferable skills, consider additional education or certifications, network in your target industry, and create a compelling narrative explaining your career transition.",
                    "advancement": "Career advancement strategies include setting clear goals, developing key skills, seeking feedback, taking on stretch assignments, building internal networks, and documenting achievements.",
                    "goal_setting": "Set SMART goals (Specific, Measurable, Achievable, Relevant, Time-bound) for your career. Consider short-term (1-2 years) and long-term (5-10 years) objectives.",
                    "networking": "Build professional relationships through industry events, LinkedIn, informational interviews, and maintaining contact with colleagues. Offer value to others in your network."
                },
                "keywords": ["career", "guidance", "change", "transition", "advancement", "goals", "planning", "growth"]
            },
            
            "skill_development": {
                "content": {
                    "continuous_learning": "Continuous skill development is crucial for career growth. Identify in-demand skills in your field, use online learning platforms, practice through projects, and obtain relevant certifications to validate your expertise.",
                    "technical_skills": "Focus on skills relevant to your field: programming languages for developers, data analysis tools for analysts, design software for designers. Stay current with industry trends.",
                    "soft_skills": "Develop communication, leadership, problem-solving, and collaboration skills. These are valuable across all industries and career levels.",
                    "certifications": "Consider industry-relevant certifications like AWS for cloud computing, PMP for project management, or Google Analytics for digital marketing."
                },
                "keywords": ["skills", "learning", "development", "training", "certification", "education", "improve"]
            },
            
            "job_search": {
                "content": {
                    "strategy": "Effective job search strategy includes setting clear goals, using multiple channels (job boards, networking, company websites), customizing applications, tracking applications, and following up appropriately.",
                    "networking": "Leverage your professional network, attend industry events, use LinkedIn effectively, and conduct informational interviews. Many jobs are filled through networking.",
                    "applications": "Customize your resume and cover letter for each application. Research the company and role thoroughly. Follow application instructions carefully.",
                    "salary_negotiation": "Research market rates, document your achievements, time the discussion appropriately, consider the entire compensation package, and be prepared to walk away if necessary."
                },
                "keywords": ["job search", "applications", "networking", "salary", "negotiation", "strategy"]
            }
        }
    
    def _load_response_templates(self):
        """Load response templates for different types of queries."""
        
        self.response_templates = {
            "resume_feedback": [
                "Based on your resume, here are some key recommendations:",
                "I've analyzed your resume and here's what I found:",
                "Here are some specific suggestions to improve your resume:"
            ],
            
            "interview_prep": [
                "For your upcoming interview, here's how to prepare:",
                "Let me help you get ready for your interview:",
                "Here's a comprehensive interview preparation plan:"
            ],
            
            "career_advice": [
                "Based on your career situation, here's my guidance:",
                "Let me provide some career advice tailored to your situation:",
                "Here are some strategic career recommendations for you:"
            ],
            
            "skill_development": [
                "Here are the skills I recommend developing:",
                "Based on current market trends, focus on these skills:",
                "To advance your career, consider developing these competencies:"
            ]
        }
    
    async def chat(self, user_message: str, user_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process user message and generate intelligent response.
        
        Args:
            user_message: User's question or message
            user_id: Unique user identifier
            context: Additional context (resume data, job info, etc.)
            
        Returns:
            Response with answer, sources, and suggestions
        """
        try:
            logger.info(f"Processing chat message for user {user_id}: {user_message[:100]}...")
            
            # Update conversation history
            self._update_conversation_history(user_id, user_message)
            
            # Analyze query intent
            intent = self._analyze_query_intent(user_message)
            
            # Generate response based on intent and context
            response = self._generate_response(user_message, intent, context, user_id)
            
            # Update conversation history with response
            self._update_conversation_history(user_id, response["answer"], is_assistant=True)
            
            return response
            
        except Exception as e:
            logger.error(f"Chat processing failed: {e}")
            return self._error_response(str(e))
    
    def _analyze_query_intent(self, message: str) -> str:
        """Analyze the user's query to determine intent."""
        message_lower = message.lower()
        
        # Resume-related queries
        if any(word in message_lower for word in ["resume", "cv", "application", "ats", "optimize"]):
            if any(word in message_lower for word in ["improve", "better", "enhance", "fix", "review"]):
                return "resume_improvement"
            elif any(word in message_lower for word in ["format", "layout", "structure"]):
                return "resume_formatting"
            else:
                return "resume_general"
        
        # Interview-related queries
        elif any(word in message_lower for word in ["interview", "questions", "preparation", "practice"]):
            if any(word in message_lower for word in ["behavioral", "star", "experience"]):
                return "interview_behavioral"
            elif any(word in message_lower for word in ["technical", "coding", "programming"]):
                return "interview_technical"
            else:
                return "interview_general"
        
        # Career guidance queries
        elif any(word in message_lower for word in ["career", "job", "transition", "change", "growth"]):
            if any(word in message_lower for word in ["change", "transition", "switch"]):
                return "career_change"
            elif any(word in message_lower for word in ["advancement", "promotion", "growth"]):
                return "career_advancement"
            else:
                return "career_general"
        
        # Skills and development queries
        elif any(word in message_lower for word in ["skill", "learn", "development", "training", "certification"]):
            return "skill_development"
        
        # Job search queries
        elif any(word in message_lower for word in ["job search", "apply", "application", "networking"]):
            return "job_search"
        
        # Salary and negotiation
        elif any(word in message_lower for word in ["salary", "negotiate", "compensation", "pay"]):
            return "salary_negotiation"
        
        else:
            return "general"
    
    def _generate_response(self, query: str, intent: str, context: Optional[Dict[str, Any]], user_id: str) -> Dict[str, Any]:
        """Generate intelligent response based on intent and context."""
        
        # Get relevant knowledge
        relevant_knowledge = self._retrieve_relevant_knowledge(intent, context)
        
        # Generate personalized response
        if intent.startswith("resume"):
            response = self._generate_resume_response(query, intent, context, relevant_knowledge)
        elif intent.startswith("interview"):
            response = self._generate_interview_response(query, intent, context, relevant_knowledge)
        elif intent.startswith("career"):
            response = self._generate_career_response(query, intent, context, relevant_knowledge)
        elif intent == "skill_development":
            response = self._generate_skill_response(query, context, relevant_knowledge)
        elif intent == "job_search":
            response = self._generate_job_search_response(query, context, relevant_knowledge)
        elif intent == "salary_negotiation":
            response = self._generate_salary_response(query, context, relevant_knowledge)
        else:
            response = self._generate_general_response(query, context)
        
        # Add sources and suggestions
        response["sources"] = self._get_sources(intent)
        response["suggestions"] = self._generate_follow_up_suggestions(intent, context)
        response["confidence"] = 0.8
        response["model"] = "simple-rag"
        
        return response
    
    def _retrieve_relevant_knowledge(self, intent: str, context: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """Retrieve relevant knowledge based on intent."""
        
        relevant_knowledge = {}
        
        # Map intent to knowledge categories
        if intent.startswith("resume"):
            relevant_knowledge = self.knowledge_base.get("resume_writing", {})
        elif intent.startswith("interview"):
            relevant_knowledge = self.knowledge_base.get("interview_preparation", {})
        elif intent.startswith("career"):
            relevant_knowledge = self.knowledge_base.get("career_guidance", {})
        elif intent == "skill_development":
            relevant_knowledge = self.knowledge_base.get("skill_development", {})
        elif intent == "job_search":
            relevant_knowledge = self.knowledge_base.get("job_search", {})
        
        return relevant_knowledge
    
    def _generate_resume_response(self, query: str, intent: str, context: Optional[Dict[str, Any]], knowledge: Dict[str, Any]) -> Dict[str, str]:
        """Generate resume-related response."""
        
        base_content = knowledge.get("content", {})
        
        if intent == "resume_improvement":
            answer = "Here are key ways to improve your resume:\n\n"
            answer += "1. **Quantify achievements**: Use specific numbers, percentages, and metrics\n"
            answer += "2. **Use action verbs**: Start bullet points with strong action words\n"
            answer += "3. **Tailor to each job**: Match keywords from job descriptions\n"
            answer += "4. **Keep it concise**: 1-2 pages maximum, focus on most relevant experience\n"
            answer += "5. **Professional formatting**: Clean, ATS-friendly layout\n\n"
            
            # Add personalized advice based on context
            if context and "resume_data" in context:
                resume_data = context["resume_data"]
                answer += "**Specific recommendations for your resume:**\n"
                
                if resume_data.get("word_count", 0) < 300:
                    answer += "• Expand your resume with more detailed descriptions\n"
                
                if not resume_data.get("skills_found"):
                    answer += "• Add a dedicated skills section\n"
                
                if resume_data.get("ats_score", 0) < 70:
                    answer += "• Optimize for ATS by including more relevant keywords\n"
            
        elif intent == "resume_formatting":
            answer = base_content.get("formatting", "")
            answer += "\n\n**Additional formatting tips:**\n"
            answer += "• Use consistent bullet points and spacing\n"
            answer += "• Bold job titles and company names\n"
            answer += "• Include dates for all positions\n"
            answer += "• Use white space effectively\n"
            
        else:
            answer = base_content.get("basics", "")
        
        return {"answer": answer}
    
    def _generate_interview_response(self, query: str, intent: str, context: Optional[Dict[str, Any]], knowledge: Dict[str, Any]) -> Dict[str, str]:
        """Generate interview-related response."""
        
        base_content = knowledge.get("content", {})
        
        if intent == "interview_behavioral":
            answer = base_content.get("behavioral", "")
            answer += "\n\n**Common behavioral questions to prepare for:**\n"
            answer += "• Tell me about a time you faced a challenge\n"
            answer += "• Describe a situation where you had to work with a difficult person\n"
            answer += "• Give an example of when you showed leadership\n"
            answer += "• How do you handle tight deadlines?\n"
            
        elif intent == "interview_technical":
            answer = base_content.get("technical", "")
            
            # Add personalized technical advice based on context
            if context and "user_profile" in context:
                skills = context["user_profile"].get("skills", [])
                if skills:
                    answer += f"\n\n**Based on your skills ({', '.join(skills[:3])}), focus on:**\n"
                    answer += "• Reviewing fundamental concepts\n"
                    answer += "• Practicing coding problems related to your expertise\n"
                    answer += "• Preparing to discuss your projects in detail\n"
            
        else:
            answer = base_content.get("basics", "")
            answer += "\n\n**Interview day tips:**\n"
            answer += "• Arrive 10-15 minutes early\n"
            answer += "• Bring multiple copies of your resume\n"
            answer += "• Prepare thoughtful questions to ask them\n"
            answer += "• Send a thank-you email within 24 hours\n"
        
        return {"answer": answer}
    
    def _generate_career_response(self, query: str, intent: str, context: Optional[Dict[str, Any]], knowledge: Dict[str, Any]) -> Dict[str, str]:
        """Generate career guidance response."""
        
        base_content = knowledge.get("content", {})
        
        if intent == "career_change":
            answer = base_content.get("career_change", "")
            answer += "\n\n**Steps for successful career transition:**\n"
            answer += "1. **Self-assessment**: Identify transferable skills\n"
            answer += "2. **Research**: Understand your target industry\n"
            answer += "3. **Network**: Connect with people in your target field\n"
            answer += "4. **Education**: Consider additional training or certifications\n"
            answer += "5. **Experience**: Gain relevant experience through projects or volunteering\n"
            
        elif intent == "career_advancement":
            answer = base_content.get("advancement", "")
            
            # Personalize based on experience level
            if context and "user_profile" in context:
                exp_years = context["user_profile"].get("experience_years", 0)
                if exp_years < 3:
                    answer += "\n\n**For early career professionals:**\n"
                    answer += "• Focus on skill development and learning\n"
                    answer += "• Seek mentorship opportunities\n"
                    answer += "• Take on challenging projects\n"
                elif exp_years >= 5:
                    answer += "\n\n**For experienced professionals:**\n"
                    answer += "• Develop leadership and management skills\n"
                    answer += "• Consider strategic roles or specializations\n"
                    answer += "• Build your professional brand and network\n"
            
        else:
            answer = base_content.get("goal_setting", "")
            answer += "\n\n**Career planning framework:**\n"
            answer += "• **Assess**: Current skills, interests, and values\n"
            answer += "• **Explore**: Career options and market trends\n"
            answer += "• **Plan**: Set short and long-term goals\n"
            answer += "• **Act**: Take concrete steps toward your goals\n"
            answer += "• **Review**: Regularly evaluate and adjust your plan\n"
        
        return {"answer": answer}
    
    def _generate_skill_response(self, query: str, context: Optional[Dict[str, Any]], knowledge: Dict[str, Any]) -> Dict[str, str]:
        """Generate skill development response."""
        
        base_content = knowledge.get("content", {})
        answer = base_content.get("continuous_learning", "")
        
        answer += "\n\n**High-demand skills by field:**\n"
        answer += "**Technology**: Python, JavaScript, Cloud Computing (AWS/Azure), Data Science, AI/ML\n"
        answer += "**Business**: Project Management, Data Analysis, Digital Marketing, Product Management\n"
        answer += "**Design**: UI/UX Design, Figma, Adobe Creative Suite, User Research\n"
        answer += "**General**: Communication, Leadership, Problem-solving, Adaptability\n"
        
        # Personalize based on user's current skills
        if context and "user_profile" in context:
            current_skills = context["user_profile"].get("skills", [])
            if current_skills:
                answer += f"\n\n**Based on your current skills ({', '.join(current_skills[:3])}), consider developing:**\n"
                
                # Suggest complementary skills
                tech_skills = ["python", "javascript", "react", "aws", "docker"]
                if any(skill.lower() in [s.lower() for s in current_skills] for skill in tech_skills):
                    answer += "• Advanced cloud technologies\n• DevOps and automation\n• Machine learning fundamentals\n"
                else:
                    answer += "• Technical skills relevant to your field\n• Data analysis and visualization\n• Digital communication tools\n"
        
        return {"answer": answer}
    
    def _generate_job_search_response(self, query: str, context: Optional[Dict[str, Any]], knowledge: Dict[str, Any]) -> Dict[str, str]:
        """Generate job search response."""
        
        base_content = knowledge.get("content", {})
        answer = base_content.get("strategy", "")
        
        answer += "\n\n**Job search checklist:**\n"
        answer += "✓ **Resume**: Tailored and ATS-optimized\n"
        answer += "✓ **LinkedIn**: Professional profile with recent updates\n"
        answer += "✓ **Portfolio**: Showcase your best work (if applicable)\n"
        answer += "✓ **Network**: Reach out to connections in target companies\n"
        answer += "✓ **Applications**: Track all applications and follow-ups\n"
        answer += "✓ **Interview prep**: Practice common questions and research companies\n"
        
        return {"answer": answer}
    
    def _generate_salary_response(self, query: str, context: Optional[Dict[str, Any]], knowledge: Dict[str, Any]) -> Dict[str, str]:
        """Generate salary negotiation response."""
        
        answer = "**Salary Negotiation Strategy:**\n\n"
        answer += "1. **Research**: Know the market rate for your role and location\n"
        answer += "2. **Document**: List your achievements and value proposition\n"
        answer += "3. **Timing**: Wait for the right moment (usually after job offer)\n"
        answer += "4. **Package**: Consider total compensation, not just base salary\n"
        answer += "5. **Practice**: Rehearse your negotiation conversation\n"
        answer += "6. **Alternatives**: Be prepared to walk away if needed\n\n"
        
        answer += "**What to negotiate:**\n"
        answer += "• Base salary\n• Signing bonus\n• Vacation time\n• Flexible work arrangements\n"
        answer += "• Professional development budget\n• Stock options or equity\n"
        
        return {"answer": answer}
    
    def _generate_general_response(self, query: str, context: Optional[Dict[str, Any]]) -> Dict[str, str]:
        """Generate general career advice response."""
        
        answer = "I'm here to help with your career questions! I can assist with:\n\n"
        answer += "🎯 **Resume Writing**: Optimization, formatting, and ATS compatibility\n"
        answer += "💼 **Interview Preparation**: Behavioral, technical, and general interview tips\n"
        answer += "🚀 **Career Guidance**: Planning, transitions, and advancement strategies\n"
        answer += "📚 **Skill Development**: Learning recommendations and career growth\n"
        answer += "🔍 **Job Search**: Strategy, networking, and application best practices\n\n"
        answer += "What specific area would you like help with?"
        
        return {"answer": answer}
    
    def _get_sources(self, intent: str) -> List[Dict[str, Any]]:
        """Get sources for the response."""
        
        sources = []
        
        if intent.startswith("resume"):
            sources.append({
                "content": "Resume writing best practices and ATS optimization guidelines",
                "category": "resume_writing",
                "relevance": 0.9
            })
        elif intent.startswith("interview"):
            sources.append({
                "content": "Interview preparation strategies and common question frameworks",
                "category": "interview_preparation", 
                "relevance": 0.9
            })
        elif intent.startswith("career"):
            sources.append({
                "content": "Career development and advancement strategies",
                "category": "career_guidance",
                "relevance": 0.9
            })
        
        return sources
    
    def _generate_follow_up_suggestions(self, intent: str, context: Optional[Dict[str, Any]]) -> List[str]:
        """Generate follow-up question suggestions."""
        
        suggestions = []
        
        if intent.startswith("resume"):
            suggestions = [
                "How can I make my resume more ATS-friendly?",
                "What are the most important sections to include?",
                "How do I quantify my achievements effectively?",
                "Should I include a cover letter?"
            ]
        elif intent.startswith("interview"):
            suggestions = [
                "What questions should I ask the interviewer?",
                "How do I handle salary negotiation?",
                "What should I do if I don't know an answer?",
                "How do I follow up after an interview?"
            ]
        elif intent.startswith("career"):
            suggestions = [
                "How do I identify my career goals?",
                "What skills should I develop for career growth?",
                "How do I build a professional network?",
                "When is the right time to change jobs?"
            ]
        else:
            suggestions = [
                "Can you review my resume?",
                "How do I prepare for interviews?",
                "What career path should I consider?",
                "How do I improve my job search strategy?"
            ]
        
        return suggestions[:4]
    
    def _update_conversation_history(self, user_id: str, message: str, is_assistant: bool = False):
        """Update conversation history for context."""
        if user_id not in self.conversation_history:
            self.conversation_history[user_id] = []
        
        self.conversation_history[user_id].append({
            "message": message,
            "is_assistant": is_assistant,
            "timestamp": datetime.now().isoformat()
        })
        
        # Keep only last 10 messages per user
        if len(self.conversation_history[user_id]) > 10:
            self.conversation_history[user_id] = self.conversation_history[user_id][-10:]
    
    def add_knowledge(self, content: str, category: str, metadata: Dict[str, Any] = None) -> bool:
        """Add new knowledge to the knowledge base."""
        try:
            if category not in self.knowledge_base:
                self.knowledge_base[category] = {"content": {}, "keywords": []}
            
            # Add content with timestamp
            timestamp = datetime.now().isoformat()
            knowledge_id = f"{category}_{timestamp}"
            
            self.knowledge_base[category]["content"][knowledge_id] = content
            
            logger.info(f"Added new knowledge: {knowledge_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add knowledge: {e}")
            return False
    
    def _error_response(self, error_msg: str) -> Dict[str, Any]:
        """Error response when processing fails."""
        return {
            "answer": "I encountered an issue processing your question. Let me know what you'd like help with regarding your career, resume, or job search, and I'll do my best to assist!",
            "confidence": 0.3,
            "model": "simple-rag-error",
            "sources": [],
            "suggestions": [
                "Can you help me improve my resume?",
                "What are good interview strategies?",
                "How do I develop my career?",
                "What should I include in my job applications?"
            ],
            "error": error_msg
        }


# Global instance
_assistant = None

def get_rag_assistant() -> SimpleRAGAssistant:
    """Get the global RAG assistant instance."""
    global _assistant
    if _assistant is None:
        _assistant = SimpleRAGAssistant()
        logger.info("Simple RAG Career Assistant instance created")
    return _assistant


