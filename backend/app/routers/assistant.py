"""
RAG-based Career Assistant API endpoints
AI-powered career guidance and resume assistance
"""

import logging
from typing import Dict, List, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models.models import Resume, User
from app.core.security import get_current_user
from app.ml.simple_rag_assistant import get_rag_assistant

logger = logging.getLogger(__name__)
router = APIRouter()

class ChatMessage(BaseModel):
    """Chat message model."""
    message: str
    context: Optional[Dict[str, Any]] = None

class ChatResponse(BaseModel):
    """Chat response model."""
    answer: str
    confidence: float
    model: str
    sources: List[Dict[str, Any]]
    suggestions: List[str]
    conversation_id: Optional[str] = None

class KnowledgeAddition(BaseModel):
    """Model for adding knowledge to the assistant."""
    content: str
    category: str
    metadata: Optional[Dict[str, Any]] = None

@router.post("/chat", response_model=ChatResponse)
async def chat_with_assistant(
    message: ChatMessage,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Chat with the RAG-based career assistant.
    Provides personalized career guidance and resume advice.
    """
    try:
        # Prepare context with user's resume data if available
        context = message.context or {}
        
        # Add user's resume information to context
        user_resumes = db.query(Resume).filter(
            Resume.user_id == current_user.id
        ).all()
        
        if user_resumes:
            # Get primary resume or most recent
            primary_resume = next(
                (r for r in user_resumes if r.is_primary), 
                user_resumes[0] if user_resumes else None
            )
            
            if primary_resume:
                context["resume_data"] = {
                    "id": primary_resume.id,
                    "filename": primary_resume.filename,
                    "extracted_text": primary_resume.extracted_text,
                    "analysis_result": primary_resume.analysis_result,
                    "ats_score": primary_resume.ats_score,
                    "word_count": len(primary_resume.extracted_text.split()) if primary_resume.extracted_text else 0,
                    "skills_found": primary_resume.analysis_result.get("skills_found", []) if primary_resume.analysis_result else [],
                    "strengths": primary_resume.analysis_result.get("strengths", []) if primary_resume.analysis_result else []
                }
        
        # Add user profile context
        context["user_profile"] = {
            "user_type": current_user.user_type,
            "experience_years": current_user.experience_years,
            "skills": current_user.skills,
            "industry": current_user.industry,
            "location": current_user.location
        }
        
        # Get assistant and process message
        assistant = get_rag_assistant()
        response = await assistant.chat(
            user_message=message.message,
            user_id=str(current_user.id),
            context=context
        )
        
        logger.info(f"Assistant chat completed for user {current_user.id}")
        
        return ChatResponse(
            answer=response["answer"],
            confidence=response["confidence"],
            model=response["model"],
            sources=response["sources"],
            suggestions=response["suggestions"],
            conversation_id=str(current_user.id)
        )
        
    except Exception as e:
        logger.error(f"Assistant chat failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Chat processing failed: {str(e)}"
        )

@router.post("/resume-feedback")
async def get_resume_feedback(
    resume_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get detailed resume feedback from the AI assistant.
    """
    try:
        # Get resume
        if resume_id:
            resume = db.query(Resume).filter(
                Resume.id == resume_id,
                Resume.user_id == current_user.id
            ).first()
        else:
            # Get primary resume
            resume = db.query(Resume).filter(
                Resume.user_id == current_user.id,
                Resume.is_primary == True
            ).first()
        
        if not resume:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Resume not found"
            )
        
        # Prepare context for resume feedback
        context = {
            "resume_data": {
                "id": resume.id,
                "filename": resume.filename,
                "extracted_text": resume.extracted_text,
                "analysis_result": resume.analysis_result,
                "ats_score": resume.ats_score,
                "word_count": len(resume.extracted_text.split()) if resume.extracted_text else 0
            }
        }
        
        # Generate comprehensive resume feedback
        feedback_message = f"""Please provide detailed feedback on my resume. 
        Current ATS score: {resume.ats_score or 'Not calculated'}
        Word count: {len(resume.extracted_text.split()) if resume.extracted_text else 0}
        
        What specific improvements can I make to increase my chances of getting interviews?"""
        
        assistant = get_rag_assistant()
        response = await assistant.chat(
            user_message=feedback_message,
            user_id=str(current_user.id),
            context=context
        )
        
        return {
            "resume_id": resume.id,
            "feedback": response["answer"],
            "confidence": response["confidence"],
            "specific_suggestions": response["suggestions"],
            "improvement_areas": _extract_improvement_areas(response["answer"]),
            "sources": response["sources"]
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Resume feedback failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Feedback generation failed: {str(e)}"
        )

@router.post("/career-guidance")
async def get_career_guidance(
    query: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get personalized career guidance based on user profile and goals.
    """
    try:
        # Prepare context with user information
        context = {
            "user_profile": {
                "user_type": current_user.user_type,
                "experience_years": current_user.experience_years,
                "skills": current_user.skills,
                "industry": current_user.industry,
                "location": current_user.location,
                "bio": current_user.bio
            }
        }
        
        # Add resume data if available
        primary_resume = db.query(Resume).filter(
            Resume.user_id == current_user.id,
            Resume.is_primary == True
        ).first()
        
        if primary_resume and primary_resume.analysis_result:
            context["resume_data"] = {
                "skills_found": primary_resume.analysis_result.get("skills_found", []),
                "strengths": primary_resume.analysis_result.get("strengths", []),
                "missing_skills": primary_resume.analysis_result.get("missing_high_value_skills", [])
            }
        
        assistant = get_rag_assistant()
        response = await assistant.chat(
            user_message=query,
            user_id=str(current_user.id),
            context=context
        )
        
        return {
            "guidance": response["answer"],
            "confidence": response["confidence"],
            "next_steps": response["suggestions"],
            "resources": response["sources"],
            "personalized": True
        }
        
    except Exception as e:
        logger.error(f"Career guidance failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Career guidance failed: {str(e)}"
        )

@router.post("/interview-prep")
async def get_interview_preparation(
    job_title: str,
    company_name: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get personalized interview preparation advice.
    """
    try:
        # Prepare context
        context = {
            "job_data": {
                "title": job_title,
                "company": company_name
            },
            "user_profile": {
                "experience_years": current_user.experience_years,
                "skills": current_user.skills
            }
        }
        
        # Add resume context
        primary_resume = db.query(Resume).filter(
            Resume.user_id == current_user.id,
            Resume.is_primary == True
        ).first()
        
        if primary_resume:
            context["resume_data"] = {
                "skills_found": primary_resume.analysis_result.get("skills_found", []) if primary_resume.analysis_result else [],
                "strengths": primary_resume.analysis_result.get("strengths", []) if primary_resume.analysis_result else []
            }
        
        prep_message = f"""I have an interview for a {job_title} position{f' at {company_name}' if company_name else ''}. 
        Can you help me prepare? What questions should I expect and how should I highlight my experience?"""
        
        assistant = get_rag_assistant()
        response = await assistant.chat(
            user_message=prep_message,
            user_id=str(current_user.id),
            context=context
        )
        
        return {
            "job_title": job_title,
            "company_name": company_name,
            "preparation_advice": response["answer"],
            "expected_questions": _extract_questions(response["answer"]),
            "key_points_to_highlight": response["suggestions"],
            "confidence": response["confidence"]
        }
        
    except Exception as e:
        logger.error(f"Interview prep failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Interview preparation failed: {str(e)}"
        )

@router.post("/skill-recommendations")
async def get_skill_recommendations(
    target_role: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """
    Get personalized skill development recommendations.
    """
    try:
        # Get user's current skills from resume
        current_skills = []
        primary_resume = db.query(Resume).filter(
            Resume.user_id == current_user.id,
            Resume.is_primary == True
        ).first()
        
        if primary_resume and primary_resume.analysis_result:
            current_skills = primary_resume.analysis_result.get("skills_found", [])
        
        # Prepare context
        context = {
            "user_profile": {
                "current_skills": current_skills,
                "experience_years": current_user.experience_years,
                "industry": current_user.industry,
                "target_role": target_role
            }
        }
        
        skill_message = f"""Based on my current skills and experience, what skills should I develop next? 
        {'My target role is: ' + target_role if target_role else 'I want to advance in my current field.'}
        
        Current skills: {', '.join(current_skills[:10]) if current_skills else 'Not specified'}"""
        
        assistant = get_rag_assistant()
        response = await assistant.chat(
            user_message=skill_message,
            user_id=str(current_user.id),
            context=context
        )
        
        return {
            "current_skills": current_skills,
            "target_role": target_role,
            "skill_recommendations": response["answer"],
            "priority_skills": response["suggestions"],
            "learning_resources": response["sources"],
            "confidence": response["confidence"]
        }
        
    except Exception as e:
        logger.error(f"Skill recommendations failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Skill recommendations failed: {str(e)}"
        )

@router.post("/add-knowledge")
async def add_knowledge_to_assistant(
    knowledge: KnowledgeAddition,
    current_user: User = Depends(get_current_user)
):
    """
    Add new knowledge to the assistant's knowledge base.
    Admin or employer users only.
    """
    if current_user.user_type not in ["employer"]:  # Could add admin role
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only employers can add knowledge to the system"
        )
    
    try:
        assistant = get_rag_assistant()
        success = assistant.add_knowledge(
            content=knowledge.content,
            category=knowledge.category,
            metadata=knowledge.metadata
        )
        
        if success:
            return {
                "message": "Knowledge added successfully",
                "category": knowledge.category,
                "content_length": len(knowledge.content)
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to add knowledge"
            )
            
    except Exception as e:
        logger.error(f"Add knowledge failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to add knowledge: {str(e)}"
        )

@router.get("/conversation-history")
async def get_conversation_history(
    current_user: User = Depends(get_current_user)
):
    """
    Get user's conversation history with the assistant.
    """
    try:
        assistant = get_rag_assistant()
        history = assistant.conversation_history.get(str(current_user.id), [])
        
        # Return last 20 messages
        recent_history = history[-20:] if len(history) > 20 else history
        
        return {
            "user_id": current_user.id,
            "total_messages": len(history),
            "recent_messages": recent_history
        }
        
    except Exception as e:
        logger.error(f"Get conversation history failed: {e}")
        return {
            "user_id": current_user.id,
            "total_messages": 0,
            "recent_messages": [],
            "error": str(e)
        }

def _extract_improvement_areas(feedback_text: str) -> List[str]:
    """Extract specific improvement areas from feedback text."""
    # Simple extraction based on common patterns
    areas = []
    
    if "skills" in feedback_text.lower():
        areas.append("Skills Enhancement")
    if "experience" in feedback_text.lower():
        areas.append("Experience Description")
    if "format" in feedback_text.lower():
        areas.append("Resume Formatting")
    if "keyword" in feedback_text.lower() or "ats" in feedback_text.lower():
        areas.append("ATS Optimization")
    if "achievement" in feedback_text.lower() or "metric" in feedback_text.lower():
        areas.append("Quantified Achievements")
    
    return areas if areas else ["General Improvements"]

def _extract_questions(prep_text: str) -> List[str]:
    """Extract potential interview questions from preparation text."""
    import re
    
    # Look for question patterns
    question_patterns = [
        r'"([^"]*\?)"',  # Questions in quotes
        r'["\']([^"\']*\?)["\']',  # Questions in single or double quotes
        r'Q:\s*([^?]*\?)',  # Q: format
        r'\d+\.\s*([^?]*\?)'  # Numbered questions
    ]
    
    questions = []
    for pattern in question_patterns:
        matches = re.findall(pattern, prep_text)
        questions.extend(matches)
    
    # Default questions if none extracted
    if not questions:
        questions = [
            "Tell me about yourself",
            "Why are you interested in this position?",
            "What are your greatest strengths?",
            "Describe a challenge you overcame"
        ]
    
    return questions[:8]  # Return up to 8 questions
