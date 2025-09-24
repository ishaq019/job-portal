"""
Career Assistant System
AI-powered career guidance and resume assistance (simplified for compatibility)
"""

import logging
import json
import os
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import asyncio
from pathlib import Path

# Basic imports
try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

logger = logging.getLogger(__name__)

class RAGCareerAssistant:
    """
    Career Assistant providing career guidance, resume improvement suggestions, and job search assistance.
    """
    
    def __init__(self):
        """Initialize the career assistant system."""
        self.is_initialized = False
        self.knowledge_base = {}
        self.conversation_history = {}
        self.vectorizer = None
        
        # Initialize system
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize RAG system components."""
        try:
            logger.info("Initializing RAG Career Assistant...")
            
            # Initialize embeddings model
            self.embeddings = HuggingFaceEmbeddings(
                model_name="sentence-transformers/all-MiniLM-L6-v2",
                model_kwargs={'device': 'cpu'}
            )
            
            # Initialize ChromaDB
            self.chroma_client = chromadb.Client(Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory="./chroma_db"
            ))
            
            # Initialize vector store
            self._initialize_vector_store()
            
            # Load knowledge base
            self._load_knowledge_base()
            
            # Initialize OpenAI (if API key available)
            openai_api_key = os.getenv('OPENAI_API_KEY')
            if openai_api_key:
                openai.api_key = openai_api_key
                self.use_openai = True
                logger.info("OpenAI API configured")
            else:
                self.use_openai = False
                logger.info("OpenAI API not configured, using local models only")
            
            self.is_initialized = True
            logger.info("RAG Career Assistant initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize RAG Career Assistant: {e}")
            self.is_initialized = False
    
    def _initialize_vector_store(self):
        """Initialize and populate vector store with career knowledge."""
        try:
            # Create or get collection
            collection_name = "career_knowledge"
            
            try:
                # Try to get existing collection
                collection = self.chroma_client.get_collection(collection_name)
                logger.info("Using existing vector store collection")
            except:
                # Create new collection if doesn't exist
                collection = self.chroma_client.create_collection(collection_name)
                logger.info("Created new vector store collection")
                
                # Populate with initial knowledge
                self._populate_initial_knowledge(collection)
            
            self.collection = collection
            
        except Exception as e:
            logger.error(f"Failed to initialize vector store: {e}")
            self.collection = None
    
    def _populate_initial_knowledge(self, collection):
        """Populate vector store with initial career knowledge."""
        
        # Career guidance knowledge base
        career_knowledge = [
            {
                "id": "resume_writing_basics",
                "content": "A good resume should be concise (1-2 pages), include contact information, professional summary, work experience with quantifiable achievements, education, and relevant skills. Use action verbs and tailor it to each job application.",
                "category": "resume_writing",
                "metadata": {"topic": "resume_basics", "importance": "high"}
            },
            {
                "id": "ats_optimization",
                "content": "ATS (Applicant Tracking System) optimization requires using relevant keywords from job descriptions, standard section headings, simple formatting, and avoiding graphics or complex layouts. Include both hard and soft skills mentioned in job postings.",
                "category": "ats_optimization",
                "metadata": {"topic": "ats", "importance": "high"}
            },
            {
                "id": "interview_preparation",
                "content": "Interview preparation involves researching the company, practicing common questions (behavioral, technical, situational), preparing questions to ask, and following the STAR method (Situation, Task, Action, Result) for behavioral questions.",
                "category": "interview_prep",
                "metadata": {"topic": "interviews", "importance": "high"}
            },
            {
                "id": "career_change_guidance",
                "content": "When changing careers, focus on transferable skills, consider additional education or certifications, network in your target industry, and create a compelling narrative explaining your career transition.",
                "category": "career_change",
                "metadata": {"topic": "career_transition", "importance": "medium"}
            },
            {
                "id": "skill_development",
                "content": "Continuous skill development is crucial for career growth. Identify in-demand skills in your field, use online learning platforms, practice through projects, and obtain relevant certifications to validate your expertise.",
                "category": "skill_development",
                "metadata": {"topic": "professional_development", "importance": "high"}
            },
            {
                "id": "networking_strategies",
                "content": "Effective networking involves building genuine relationships, attending industry events, utilizing LinkedIn professionally, offering value to others, and maintaining regular contact with your professional network.",
                "category": "networking",
                "metadata": {"topic": "networking", "importance": "medium"}
            },
            {
                "id": "salary_negotiation",
                "content": "Salary negotiation requires research on market rates, documenting your achievements, timing the discussion appropriately, considering the entire compensation package, and being prepared to walk away if necessary.",
                "category": "salary_negotiation",
                "metadata": {"topic": "negotiation", "importance": "medium"}
            },
            {
                "id": "job_search_strategy",
                "content": "Effective job search strategy includes setting clear goals, using multiple channels (job boards, networking, company websites), customizing applications, tracking applications, and following up appropriately.",
                "category": "job_search",
                "metadata": {"topic": "job_hunting", "importance": "high"}
            }
        ]
        
        # Add documents to collection
        documents = []
        metadatas = []
        ids = []
        
        for item in career_knowledge:
            documents.append(item["content"])
            metadatas.append({
                "category": item["category"],
                **item["metadata"]
            })
            ids.append(item["id"])
        
        # Generate embeddings and add to collection
        collection.add(
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )
        
        logger.info(f"Added {len(career_knowledge)} documents to knowledge base")
    
    def _load_knowledge_base(self):
        """Load additional structured knowledge base."""
        self.knowledge_base = {
            "resume_sections": {
                "contact_info": {
                    "required": ["name", "phone", "email", "location"],
                    "optional": ["linkedin", "portfolio", "website"],
                    "tips": "Keep contact information current and professional"
                },
                "professional_summary": {
                    "length": "2-3 sentences",
                    "content": "Key achievements, years of experience, core skills",
                    "tips": "Tailor to each job application"
                },
                "work_experience": {
                    "format": "Company, Title, Dates, Achievements",
                    "achievements": "Use STAR method and quantify results",
                    "tips": "Focus on impact and results, not just responsibilities"
                },
                "skills": {
                    "technical": "Programming languages, tools, technologies",
                    "soft": "Communication, leadership, problem-solving",
                    "tips": "Match skills to job requirements"
                }
            },
            
            "common_questions": {
                "behavioral": [
                    "Tell me about a time when you faced a challenge at work",
                    "Describe a situation where you had to work with a difficult team member",
                    "Give an example of a goal you set and how you achieved it"
                ],
                "technical": [
                    "What programming languages are you most comfortable with?",
                    "How do you approach debugging a complex problem?",
                    "Describe your experience with [specific technology]"
                ],
                "situational": [
                    "How would you handle a tight deadline with competing priorities?",
                    "What would you do if you disagreed with your manager's decision?",
                    "How would you explain a technical concept to a non-technical person?"
                ]
            },
            
            "industry_insights": {
                "technology": {
                    "trending_skills": ["Python", "Cloud Computing", "AI/ML", "DevOps", "Cybersecurity"],
                    "growth_areas": ["Data Science", "Full Stack Development", "Cloud Architecture"],
                    "salary_ranges": {"entry": "50k-70k", "mid": "70k-100k", "senior": "100k-150k+"}
                },
                "finance": {
                    "trending_skills": ["Financial Modeling", "Risk Management", "Regulatory Compliance"],
                    "growth_areas": ["Fintech", "Quantitative Analysis", "ESG Investing"],
                    "salary_ranges": {"entry": "60k-80k", "mid": "80k-120k", "senior": "120k-200k+"}
                }
            }
        }
    
    async def chat(self, user_message: str, user_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process user message and generate intelligent response using RAG.
        
        Args:
            user_message: User's question or message
            user_id: Unique user identifier
            context: Additional context (resume data, job info, etc.)
            
        Returns:
            Response with answer, sources, and suggestions
        """
        if not self.is_initialized:
            return self._fallback_response(user_message)
        
        try:
            logger.info(f"Processing chat message for user {user_id}: {user_message[:100]}...")
            
            # Update conversation history
            self._update_conversation_history(user_id, user_message)
            
            # Retrieve relevant knowledge
            relevant_docs = await self._retrieve_relevant_knowledge(user_message, context)
            
            # Generate response
            response = await self._generate_response(user_message, relevant_docs, user_id, context)
            
            # Update conversation history with response
            self._update_conversation_history(user_id, response["answer"], is_assistant=True)
            
            return response
            
        except Exception as e:
            logger.error(f"Chat processing failed: {e}")
            return self._error_response(str(e))
    
    async def _retrieve_relevant_knowledge(self, query: str, context: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """Retrieve relevant knowledge from vector store."""
        try:
            if not self.collection:
                return []
            
            # Query vector store
            results = self.collection.query(
                query_texts=[query],
                n_results=5,
                include=["documents", "metadatas", "distances"]
            )
            
            relevant_docs = []
            if results["documents"] and results["documents"][0]:
                for i, doc in enumerate(results["documents"][0]):
                    relevant_docs.append({
                        "content": doc,
                        "metadata": results["metadatas"][0][i] if results["metadatas"] else {},
                        "similarity": 1 - results["distances"][0][i] if results["distances"] else 0
                    })
            
            # Add context-specific knowledge
            if context:
                context_docs = self._get_context_specific_knowledge(query, context)
                relevant_docs.extend(context_docs)
            
            return relevant_docs
            
        except Exception as e:
            logger.error(f"Knowledge retrieval failed: {e}")
            return []
    
    def _get_context_specific_knowledge(self, query: str, context: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Get context-specific knowledge based on user data."""
        context_docs = []
        
        # Resume-specific advice
        if "resume_data" in context:
            resume_data = context["resume_data"]
            
            # Check for common resume issues
            if resume_data.get("word_count", 0) < 300:
                context_docs.append({
                    "content": "Your resume appears to be quite short. Consider expanding it with more detailed descriptions of your experience, achievements, and skills. Aim for 1-2 pages for most positions.",
                    "metadata": {"type": "resume_feedback", "issue": "length"},
                    "similarity": 0.9
                })
            
            if not resume_data.get("skills_found"):
                context_docs.append({
                    "content": "Your resume lacks clearly identifiable skills. Add a dedicated skills section with both technical and soft skills relevant to your target positions.",
                    "metadata": {"type": "resume_feedback", "issue": "skills"},
                    "similarity": 0.9
                })
        
        # Job-specific advice
        if "job_data" in context:
            job_data = context["job_data"]
            job_skills = job_data.get("skills_required", [])
            
            if job_skills:
                context_docs.append({
                    "content": f"For this position, focus on highlighting these key skills: {', '.join(job_skills[:5])}. Make sure these appear prominently in your resume and cover letter.",
                    "metadata": {"type": "job_specific", "skills": job_skills},
                    "similarity": 0.8
                })
        
        return context_docs
    
    async def _generate_response(self, query: str, relevant_docs: List[Dict[str, Any]], user_id: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate intelligent response using retrieved knowledge."""
        
        # Prepare context for response generation
        knowledge_context = "\n\n".join([
            f"Knowledge: {doc['content']}" 
            for doc in relevant_docs[:3]  # Use top 3 most relevant
        ])
        
        # Get conversation history
        history = self.conversation_history.get(user_id, [])
        recent_history = history[-4:] if len(history) > 4 else history  # Last 2 exchanges
        
        # Generate response based on available models
        if self.use_openai:
            response = await self._generate_openai_response(query, knowledge_context, recent_history, context)
        else:
            response = self._generate_local_response(query, knowledge_context, relevant_docs, context)
        
        # Add sources and suggestions
        response["sources"] = [
            {
                "content": doc["content"][:200] + "..." if len(doc["content"]) > 200 else doc["content"],
                "category": doc["metadata"].get("category", "general"),
                "relevance": doc["similarity"]
            }
            for doc in relevant_docs[:3]
        ]
        
        response["suggestions"] = self._generate_follow_up_suggestions(query, context)
        
        return response
    
    async def _generate_openai_response(self, query: str, knowledge_context: str, history: List[str], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate response using OpenAI API."""
        try:
            # Prepare system message
            system_message = """You are a professional career advisor and resume expert. 
            Use the provided knowledge context to give helpful, accurate, and personalized advice. 
            Be encouraging and practical in your responses. If you don't know something, admit it rather than guessing."""
            
            # Prepare user message with context
            user_message = f"""
            Question: {query}
            
            Relevant Knowledge:
            {knowledge_context}
            
            Please provide a helpful and specific answer based on this knowledge.
            """
            
            response = await openai.ChatCompletion.acreate(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_message},
                    {"role": "user", "content": user_message}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return {
                "answer": response.choices[0].message.content.strip(),
                "confidence": 0.9,
                "model": "openai-gpt-3.5"
            }
            
        except Exception as e:
            logger.error(f"OpenAI response generation failed: {e}")
            return self._generate_local_response(query, knowledge_context, [], context)
    
    def _generate_local_response(self, query: str, knowledge_context: str, relevant_docs: List[Dict[str, Any]], context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Generate response using local knowledge matching."""
        
        # Simple response generation based on query patterns
        query_lower = query.lower()
        
        # Resume-related queries
        if any(word in query_lower for word in ["resume", "cv", "application"]):
            if "improve" in query_lower or "better" in query_lower:
                answer = self._get_resume_improvement_advice(context)
            elif "ats" in query_lower:
                answer = self._get_ats_advice()
            elif "format" in query_lower:
                answer = self._get_resume_format_advice()
            else:
                answer = "I can help you improve your resume! What specific aspect would you like advice on - content, formatting, ATS optimization, or overall structure?"
        
        # Interview-related queries
        elif any(word in query_lower for word in ["interview", "questions", "preparation"]):
            answer = self._get_interview_advice(query_lower)
        
        # Career guidance queries
        elif any(word in query_lower for word in ["career", "job", "transition", "change"]):
            answer = self._get_career_advice(query_lower, context)
        
        # Skills and development queries
        elif any(word in query_lower for word in ["skill", "learn", "development", "training"]):
            answer = self._get_skill_development_advice(context)
        
        # Use relevant docs if available
        elif relevant_docs:
            # Find most relevant document
            best_doc = max(relevant_docs, key=lambda x: x.get("similarity", 0))
            answer = f"Based on career guidance best practices: {best_doc['content']}"
        
        else:
            answer = "I'm here to help with your career questions! I can assist with resume writing, interview preparation, career planning, skill development, and job search strategies. What would you like to know more about?"
        
        return {
            "answer": answer,
            "confidence": 0.7,
            "model": "local-knowledge"
        }
    
    def _get_resume_improvement_advice(self, context: Optional[Dict[str, Any]] = None) -> str:
        """Generate resume improvement advice."""
        base_advice = """Here are key ways to improve your resume:

1. **Quantify achievements**: Use specific numbers, percentages, and metrics
2. **Use action verbs**: Start bullet points with strong action words
3. **Tailor to each job**: Match keywords from job descriptions
4. **Keep it concise**: 1-2 pages maximum, focus on most relevant experience
5. **Professional formatting**: Clean, ATS-friendly layout"""
        
        if context and "resume_data" in context:
            resume_data = context["resume_data"]
            specific_advice = []
            
            if resume_data.get("word_count", 0) < 300:
                specific_advice.append("• Expand your resume with more detailed descriptions")
            
            if not resume_data.get("skills_found"):
                specific_advice.append("• Add a dedicated skills section")
            
            if len(resume_data.get("strengths", [])) < 3:
                specific_advice.append("• Highlight more of your key accomplishments")
            
            if specific_advice:
                base_advice += f"\n\n**Specific recommendations for your resume:**\n" + "\n".join(specific_advice)
        
        return base_advice
    
    def _get_ats_advice(self) -> str:
        """Generate ATS optimization advice."""
        return """To optimize your resume for ATS (Applicant Tracking Systems):

1. **Use standard section headings**: Work Experience, Education, Skills
2. **Include relevant keywords**: Match terms from job descriptions
3. **Simple formatting**: Avoid tables, graphics, or complex layouts
4. **Standard fonts**: Use Arial, Calibri, or Times New Roman
5. **File format**: Submit as .docx or .pdf (check job posting preferences)
6. **Spell out acronyms**: Include both "Search Engine Optimization (SEO)" and "SEO"
7. **Include both hard and soft skills**: Technical abilities and interpersonal skills"""
    
    def _get_resume_format_advice(self) -> str:
        """Generate resume formatting advice."""
        return """Best practices for resume formatting:

**Structure:**
1. Contact Information (top)
2. Professional Summary (2-3 lines)
3. Work Experience (reverse chronological)
4. Education
5. Skills
6. Additional sections (certifications, projects, etc.)

**Formatting Tips:**
• Use 10-12 point font size
• Consistent bullet points and spacing
• Bold job titles and company names
• Include dates for all positions
• Use white space effectively
• Keep margins at 0.5-1 inch"""
    
    def _get_interview_advice(self, query: str) -> str:
        """Generate interview preparation advice."""
        if "behavioral" in query:
            return """For behavioral interviews, use the STAR method:

**S**ituation: Describe the context
**T**ask: Explain what needed to be done
**A**ction: Detail what you did
**R**esult: Share the outcome

Common behavioral questions:
• "Tell me about a time you faced a challenge"
• "Describe a situation where you had to work with a difficult person"
• "Give an example of when you showed leadership"

Prepare 5-7 STAR stories covering different scenarios."""
        
        elif "technical" in query:
            return """Technical interview preparation:

1. **Review fundamentals**: Core concepts in your field
2. **Practice coding**: Use platforms like LeetCode, HackerRank
3. **Understand the role**: Study job requirements thoroughly
4. **Prepare examples**: Be ready to discuss your projects in detail
5. **Ask questions**: Show interest in their technical challenges
6. **Think out loud**: Explain your problem-solving process"""
        
        else:
            return """General interview preparation tips:

**Before the interview:**
• Research the company and role thoroughly
• Prepare thoughtful questions to ask them
• Practice your elevator pitch
• Plan your outfit and route

**During the interview:**
• Arrive 10-15 minutes early
• Maintain good eye contact and posture
• Listen actively and ask clarifying questions
• Provide specific examples in your answers

**After the interview:**
• Send a thank-you email within 24 hours
• Reiterate your interest and key qualifications"""
    
    def _get_career_advice(self, query: str, context: Optional[Dict[str, Any]] = None) -> str:
        """Generate career guidance advice."""
        if "change" in query or "transition" in query:
            return """Career transition strategies:

1. **Assess transferable skills**: Identify what carries over
2. **Research target industry**: Understand requirements and culture
3. **Network strategically**: Connect with people in your target field
4. **Consider education**: May need additional training or certifications
5. **Create transition story**: Explain your "why" compellingly
6. **Start gradually**: Consider freelance work or projects in new field"""
        
        elif "growth" in query or "advancement" in query:
            return """Career advancement strategies:

1. **Set clear goals**: Define what advancement means to you
2. **Develop key skills**: Both technical and leadership abilities
3. **Seek feedback**: Regular check-ins with manager and peers
4. **Take on stretch assignments**: Volunteer for challenging projects
5. **Build internal network**: Relationships across departments
6. **Document achievements**: Keep track of your impact and results"""
        
        else:
            return """General career guidance:

**Self-Assessment:**
• Identify your values, interests, and strengths
• Consider what motivates and energizes you
• Assess your current skills and gaps

**Goal Setting:**
• Set specific, measurable career objectives
• Create short-term and long-term plans
• Regularly review and adjust your goals

**Continuous Learning:**
• Stay current with industry trends
• Develop both technical and soft skills
• Seek mentorship and coaching opportunities"""
    
    def _get_skill_development_advice(self, context: Optional[Dict[str, Any]] = None) -> str:
        """Generate skill development advice."""
        return """Effective skill development strategies:

**Identify Priority Skills:**
• Research job postings in your target roles
• Ask for feedback from managers and peers
• Consider industry trends and future needs

**Learning Approaches:**
• Online courses (Coursera, Udemy, LinkedIn Learning)
• Professional certifications
• Hands-on projects and practice
• Mentorship and coaching
• Industry conferences and workshops

**Skill Validation:**
• Build a portfolio of work examples
• Obtain relevant certifications
• Contribute to open-source projects
• Volunteer for projects using new skills"""
    
    def _generate_follow_up_suggestions(self, query: str, context: Optional[Dict[str, Any]] = None) -> List[str]:
        """Generate follow-up question suggestions."""
        suggestions = []
        
        query_lower = query.lower()
        
        if "resume" in query_lower:
            suggestions = [
                "How can I make my resume more ATS-friendly?",
                "What are the most important sections to include?",
                "How do I quantify my achievements effectively?",
                "Should I include a cover letter?"
            ]
        elif "interview" in query_lower:
            suggestions = [
                "What questions should I ask the interviewer?",
                "How do I handle salary negotiation?",
                "What should I do if I don't know an answer?",
                "How do I follow up after an interview?"
            ]
        elif "career" in query_lower:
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
        
        return suggestions[:4]  # Return top 4 suggestions
    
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
        """Add new knowledge to the vector store."""
        try:
            if not self.collection:
                return False
            
            # Generate unique ID
            doc_id = f"{category}_{datetime.now().timestamp()}"
            
            # Add to collection
            self.collection.add(
                documents=[content],
                metadatas=[{"category": category, **(metadata or {})}],
                ids=[doc_id]
            )
            
            logger.info(f"Added new knowledge document: {doc_id}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to add knowledge: {e}")
            return False
    
    def _fallback_response(self, query: str) -> Dict[str, Any]:
        """Fallback response when system is not initialized."""
        return {
            "answer": "I'm currently initializing my knowledge base. Please try again in a moment, or feel free to ask me about resume writing, interview preparation, or career guidance!",
            "confidence": 0.5,
            "model": "fallback",
            "sources": [],
            "suggestions": [
                "How can I improve my resume?",
                "What should I expect in an interview?",
                "How do I plan my career path?",
                "What skills are in demand?"
            ]
        }
    
    def _error_response(self, error_msg: str) -> Dict[str, Any]:
        """Error response when processing fails."""
        return {
            "answer": "I encountered an issue processing your question. Let me know what you'd like help with regarding your career, resume, or job search, and I'll do my best to assist!",
            "confidence": 0.3,
            "model": "error",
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

def get_rag_assistant() -> RAGCareerAssistant:
    """Get the global RAG assistant instance."""
    global _assistant
    if _assistant is None:
        _assistant = RAGCareerAssistant()
        logger.info("RAG Career Assistant instance created")
    return _assistant
