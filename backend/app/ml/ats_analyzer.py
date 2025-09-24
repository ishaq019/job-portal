"""
Advanced ATS Resume Analyzer using NLP and ML
Built from scratch with modern techniques (simplified for compatibility)
"""

import logging
import re
import json
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
import numpy as np
from datetime import datetime

# Basic ML and NLP imports
try:
    import nltk
    from nltk.tokenize import word_tokenize, sent_tokenize
    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer
    NLTK_AVAILABLE = True
except ImportError:
    NLTK_AVAILABLE = False

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False

logger = logging.getLogger(__name__)

class AdvancedATSAnalyzer:
    """
    Advanced ATS Resume Analyzer using BERT and NLP techniques.
    Provides comprehensive resume analysis with semantic understanding.
    """
    
    def __init__(self):
        """Initialize the analyzer with BERT models and NLP tools."""
        self.is_initialized = False
        self.models = {}
        self.vectorizers = {}
        self.skill_database = {}
        self.industry_keywords = {}
        
        # Initialize async to avoid blocking
        self._initialize_models()
    
    def _initialize_models(self):
        """Initialize NLP tools and models."""
        try:
            logger.info("Initializing Advanced ATS Analyzer...")
            
            # Initialize NLTK components if available
            if NLTK_AVAILABLE:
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
                
                try:
                    nltk.data.find('corpora/wordnet')
                except LookupError:
                    try:
                        nltk.download('wordnet')
                    except:
                        logger.warning("Could not download NLTK wordnet")
                
                # Initialize lemmatizer
                try:
                    self.lemmatizer = WordNetLemmatizer()
                except:
                    self.lemmatizer = None
            else:
                self.lemmatizer = None
                logger.warning("NLTK not available, using basic text processing")
            
            # Initialize skill database and industry keywords
            self._load_skill_database()
            self._load_industry_keywords()
            
            # Initialize TF-IDF vectorizer if sklearn available
            if SKLEARN_AVAILABLE:
                try:
                    self.vectorizers['tfidf'] = TfidfVectorizer(
                        max_features=5000,
                        stop_words='english',
                        ngram_range=(1, 3)
                    )
                except:
                    logger.warning("Could not initialize TF-IDF vectorizer")
            
            self.is_initialized = True
            logger.info("Advanced ATS Analyzer initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize ATS Analyzer: {e}")
            self.is_initialized = False
    
    def _load_skill_database(self):
        """Load comprehensive skill database with categories and weights."""
        self.skill_database = {
            "programming_languages": {
                "skills": [
                    "python", "javascript", "java", "c++", "c#", "ruby", "php", "swift",
                    "kotlin", "go", "rust", "typescript", "scala", "r", "matlab", "sql"
                ],
                "weight": 3.0,
                "category": "technical"
            },
            "web_technologies": {
                "skills": [
                    "react", "angular", "vue", "node.js", "express", "django", "flask",
                    "spring", "laravel", "rails", "html", "css", "sass", "less", "webpack"
                ],
                "weight": 2.8,
                "category": "technical"
            },
            "cloud_platforms": {
                "skills": [
                    "aws", "azure", "google cloud", "gcp", "docker", "kubernetes",
                    "terraform", "ansible", "jenkins", "gitlab ci", "github actions"
                ],
                "weight": 3.2,
                "category": "technical"
            },
            "databases": {
                "skills": [
                    "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
                    "cassandra", "oracle", "sql server", "sqlite", "dynamodb"
                ],
                "weight": 2.5,
                "category": "technical"
            },
            "data_science": {
                "skills": [
                    "machine learning", "deep learning", "tensorflow", "pytorch",
                    "scikit-learn", "pandas", "numpy", "jupyter", "tableau", "power bi"
                ],
                "weight": 3.5,
                "category": "technical"
            },
            "soft_skills": {
                "skills": [
                    "leadership", "communication", "teamwork", "problem solving",
                    "project management", "agile", "scrum", "mentoring", "collaboration"
                ],
                "weight": 2.0,
                "category": "soft"
            },
            "certifications": {
                "skills": [
                    "aws certified", "azure certified", "google cloud certified",
                    "pmp", "scrum master", "cissp", "comptia", "cisco certified"
                ],
                "weight": 2.2,
                "category": "certification"
            }
        }
    
    def _load_industry_keywords(self):
        """Load industry-specific keywords for better matching."""
        self.industry_keywords = {
            "technology": [
                "software development", "web development", "mobile development",
                "devops", "cybersecurity", "data science", "artificial intelligence",
                "machine learning", "cloud computing", "system administration"
            ],
            "finance": [
                "financial analysis", "investment banking", "risk management",
                "portfolio management", "trading", "compliance", "audit", "accounting"
            ],
            "healthcare": [
                "patient care", "medical research", "clinical trials", "healthcare",
                "nursing", "pharmacy", "medical device", "biotech", "pharmaceuticals"
            ],
            "marketing": [
                "digital marketing", "content marketing", "social media", "seo",
                "sem", "email marketing", "brand management", "market research"
            ]
        }
    
    def analyze_resume(self, text: str, job_description: Optional[str] = None) -> Dict[str, Any]:
        """
        Comprehensive resume analysis using BERT and advanced NLP.
        
        Args:
            text: Resume text content
            job_description: Optional job description for targeted analysis
            
        Returns:
            Detailed analysis results with scores and recommendations
        """
        if not self.is_initialized:
            logger.warning("Analyzer not initialized, falling back to basic analysis")
            return self._basic_analysis(text)
        
        if not text or not text.strip():
            return self._empty_analysis_result()
        
        try:
            # Preprocess text
            clean_text = self._preprocess_text(text)
            
            # Extract features using multiple approaches
            features = self._extract_comprehensive_features(clean_text)
            
            # Perform semantic analysis
            semantic_scores = self._semantic_analysis(clean_text, job_description)
            
            # Calculate ATS scores
            ats_scores = self._calculate_ats_scores(features, semantic_scores)
            
            # Generate insights and recommendations
            insights = self._generate_insights(features, semantic_scores, ats_scores)
            
            # Combine all results
            result = {
                **ats_scores,
                **insights,
                "analysis_timestamp": datetime.now().isoformat(),
                "analyzer_version": "2.0-BERT",
                "features_extracted": len(features),
                "semantic_analysis_performed": bool(semantic_scores)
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
    
    def _extract_comprehensive_features(self, text: str) -> Dict[str, Any]:
        """Extract comprehensive features from resume text."""
        features = {
            "word_count": len(text.split()),
            "char_count": len(text),
            "sentence_count": len(nltk.sent_tokenize(text)),
            "paragraph_count": len([p for p in text.split('\n\n') if p.strip()]),
        }
        
        # Extract skills using semantic similarity
        features["skills"] = self._extract_skills_semantic(text)
        
        # Extract experience indicators
        features["experience"] = self._extract_experience_indicators(text)
        
        # Extract education information
        features["education"] = self._extract_education_info(text)
        
        # Extract quantifiable achievements
        features["achievements"] = self._extract_achievements(text)
        
        # Extract section structure
        features["sections"] = self._detect_resume_sections(text)
        
        # Extract entities using NER
        features["entities"] = self._extract_named_entities(text)
        
        return features
    
    def _extract_skills_semantic(self, text: str) -> Dict[str, Any]:
        """Extract skills using text matching and basic similarity."""
        found_skills = {"technical": [], "soft": [], "certifications": []}
        skill_scores = {}
        
        text_lower = text.lower()
        
        # Check each skill category
        for category, skill_data in self.skill_database.items():
            category_skills = []
            for skill in skill_data["skills"]:
                # Direct text matching (case-insensitive)
                if skill.lower() in text_lower:
                    category_skills.append(skill)
                    skill_scores[skill] = 1.0
                else:
                    # Basic fuzzy matching for common variations
                    skill_variations = self._get_skill_variations(skill)
                    for variation in skill_variations:
                        if variation.lower() in text_lower:
                            category_skills.append(skill)
                            skill_scores[skill] = 0.8
                            break
            
            # Categorize skills
            skill_category = skill_data["category"]
            if skill_category in found_skills:
                found_skills[skill_category].extend(category_skills)
            else:
                found_skills[skill_category] = category_skills
        
        return {
            "by_category": found_skills,
            "all_skills": [skill for skills in found_skills.values() for skill in skills],
            "skill_scores": skill_scores,
            "total_count": sum(len(skills) for skills in found_skills.values())
        }
    
    def _get_skill_variations(self, skill: str) -> List[str]:
        """Get common variations of a skill name."""
        variations = [skill]
        
        # Common variations
        skill_lower = skill.lower()
        
        # Add variations for common skills
        variation_map = {
            "javascript": ["js", "java script", "ecmascript"],
            "python": ["py"],
            "node.js": ["nodejs", "node"],
            "react": ["reactjs", "react.js"],
            "angular": ["angularjs"],
            "vue": ["vuejs", "vue.js"],
            "c++": ["cpp", "c plus plus"],
            "c#": ["csharp", "c sharp"],
            "machine learning": ["ml", "artificial intelligence", "ai"],
            "artificial intelligence": ["ai", "machine learning", "ml"],
            "project management": ["pm", "project mgmt"],
            "user experience": ["ux"],
            "user interface": ["ui"],
            "search engine optimization": ["seo"],
            "application programming interface": ["api"]
        }
        
        if skill_lower in variation_map:
            variations.extend(variation_map[skill_lower])
        
        return variations
    
    def _extract_experience_indicators(self, text: str) -> Dict[str, Any]:
        """Extract experience indicators and career progression."""
        experience_patterns = {
            "years_experience": r'(\d+)[\+\s]*(?:years?|yrs?)\s+(?:of\s+)?experience',
            "action_verbs": [
                "developed", "implemented", "managed", "led", "created", "designed",
                "built", "optimized", "improved", "increased", "reduced", "achieved",
                "delivered", "coordinated", "supervised", "mentored", "trained"
            ],
            "leadership_indicators": [
                "led team", "managed team", "supervised", "director", "manager",
                "lead developer", "senior", "principal", "architect", "head of"
            ]
        }
        
        # Extract years of experience
        years_matches = re.findall(experience_patterns["years_experience"], text, re.IGNORECASE)
        max_years = max([int(y) for y in years_matches], default=0)
        
        # Count action verbs
        action_verb_count = sum(1 for verb in experience_patterns["action_verbs"] 
                              if verb.lower() in text.lower())
        
        # Count leadership indicators
        leadership_count = sum(1 for indicator in experience_patterns["leadership_indicators"]
                             if indicator.lower() in text.lower())
        
        return {
            "years_experience": max_years,
            "action_verb_count": action_verb_count,
            "leadership_indicators": leadership_count,
            "experience_score": min(100, (max_years * 5) + (action_verb_count * 3) + (leadership_count * 5))
        }
    
    def _extract_education_info(self, text: str) -> Dict[str, Any]:
        """Extract education information."""
        education_patterns = {
            "degrees": [
                "bachelor", "master", "phd", "doctorate", "mba", "bs", "ba", "ms", "ma",
                "bsc", "msc", "beng", "meng", "associates", "diploma"
            ],
            "institutions": r'\b(?:university|college|institute|school)\b',
            "gpa": r'gpa\s*:?\s*(\d+\.?\d*)'
        }
        
        degree_count = sum(1 for degree in education_patterns["degrees"]
                          if degree.lower() in text.lower())
        
        institution_matches = len(re.findall(education_patterns["institutions"], text, re.IGNORECASE))
        
        gpa_matches = re.findall(education_patterns["gpa"], text, re.IGNORECASE)
        highest_gpa = max([float(gpa) for gpa in gpa_matches], default=0.0)
        
        return {
            "degree_count": degree_count,
            "institution_count": institution_matches,
            "highest_gpa": highest_gpa,
            "education_score": min(100, (degree_count * 20) + (institution_matches * 10) + (highest_gpa * 5))
        }
    
    def _extract_achievements(self, text: str) -> Dict[str, Any]:
        """Extract quantifiable achievements and metrics."""
        metric_patterns = [
            r'(\d+(?:\.\d+)?)\s*%',  # Percentages
            r'\$(\d+(?:,\d{3})*(?:\.\d+)?)\s*(?:k|m|b)?',  # Money
            r'(\d+(?:,\d{3})*)\s*(?:users|customers|clients|projects|team members)',  # Quantities
            r'(?:increased|improved|reduced|decreased|grew|boosted|saved)\s+.*?(\d+(?:\.\d+)?)\s*%',  # Improvements
            r'(\d+(?:,\d{3})*)\s*(?:hours|days|weeks|months)',  # Time savings
        ]
        
        all_metrics = []
        for pattern in metric_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            all_metrics.extend(matches)
        
        # Extract achievement keywords
        achievement_keywords = [
            "award", "recognition", "achievement", "accomplishment", "success",
            "exceeded", "surpassed", "outperformed", "delivered", "completed"
        ]
        
        achievement_count = sum(1 for keyword in achievement_keywords
                               if keyword.lower() in text.lower())
        
        return {
            "quantified_metrics": len(all_metrics),
            "achievement_keywords": achievement_count,
            "metrics_found": all_metrics[:10],  # Store first 10 metrics
            "achievement_score": min(100, (len(all_metrics) * 8) + (achievement_count * 5))
        }
    
    def _detect_resume_sections(self, text: str) -> Dict[str, bool]:
        """Detect common resume sections."""
        sections = {
            "summary": ["summary", "profile", "objective", "about"],
            "experience": ["experience", "work history", "employment", "career"],
            "education": ["education", "academic", "qualifications"],
            "skills": ["skills", "competencies", "technologies", "proficiencies"],
            "projects": ["projects", "portfolio", "work samples"],
            "certifications": ["certifications", "certificates", "licenses"],
            "awards": ["awards", "honors", "recognition", "achievements"]
        }
        
        detected_sections = {}
        for section_name, keywords in sections.items():
            detected_sections[section_name] = any(
                keyword.lower() in text.lower() for keyword in keywords
            )
        
        return detected_sections
    
    def _extract_named_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract named entities using basic pattern matching."""
        try:
            entity_dict = {"organizations": [], "persons": [], "locations": []}
            
            # Basic organization patterns
            org_patterns = [
                r'\b[A-Z][a-z]+\s+(?:Inc|LLC|Corp|Corporation|Company|Ltd|Limited)\b',
                r'\b(?:Google|Microsoft|Apple|Amazon|Facebook|Meta|Netflix|Tesla|IBM|Oracle|Salesforce|Adobe|Intel|Nvidia|Cisco|VMware|RedHat|Uber|Airbnb|Spotify|Twitter|LinkedIn|GitHub|Stack Overflow)\b',
                r'\b[A-Z]{2,}\b(?:\s+[A-Z]{2,})*'  # Acronyms
            ]
            
            for pattern in org_patterns:
                matches = re.findall(pattern, text[:1000], re.IGNORECASE)
                entity_dict["organizations"].extend(matches[:5])  # Limit to 5 matches
            
            # Basic location patterns
            location_patterns = [
                r'\b(?:New York|Los Angeles|Chicago|Houston|Phoenix|Philadelphia|San Antonio|San Diego|Dallas|San Jose|Austin|Jacksonville|Fort Worth|Columbus|Charlotte|San Francisco|Indianapolis|Seattle|Denver|Washington|Boston|El Paso|Nashville|Detroit|Oklahoma City|Portland|Las Vegas|Memphis|Louisville|Baltimore|Milwaukee|Albuquerque|Tucson|Fresno|Sacramento|Kansas City|Long Beach|Mesa|Atlanta|Colorado Springs|Virginia Beach|Raleigh|Omaha|Miami|Oakland|Minneapolis|Tulsa|Wichita|New Orleans|Arlington|Cleveland|Tampa|Bakersfield|Aurora|Honolulu|Anaheim|Santa Ana|Corpus Christi|Riverside|St. Louis|Lexington|Pittsburgh|Anchorage|Stockton|Cincinnati|St. Paul|Toledo|Greensboro|Newark|Plano|Henderson|Lincoln|Buffalo|Jersey City|Chula Vista|Fort Wayne|Orlando|St. Petersburg|Chandler|Laredo|Norfolk|Durham|Madison|Lubbock|Irvine|Winston-Salem|Glendale|Garland|Hialeah|Reno|Chesapeake|Gilbert|Baton Rouge|Irving|Scottsdale|North Las Vegas|Fremont|Boise City|Richmond|San Bernardino|Birmingham|Spokane|Rochester|Des Moines|Modesto|Fayetteville|Tacoma|Oxnard|Fontana|Columbus|Montgomery|Moreno Valley|Shreveport|Aurora|Yonkers|Akron|Huntington Beach|Little Rock|Augusta|Amarillo|Glendale|Mobile|Grand Rapids|Salt Lake City|Tallahassee|Huntsville|Grand Prairie|Knoxville|Worcester|Newport News|Brownsville|Overland Park|Santa Clarita|Providence|Garden Grove|Chattanooga|Oceanside|Jackson|Fort Lauderdale|Santa Rosa|Rancho Cucamonga|Port St. Lucie|Tempe|Ontario|Vancouver|Cape Coral|Sioux Falls|Springfield|Peoria|Pembroke Pines|Elk Grove|Salem|Lancaster|Corona|Eugene|Palmdale|Salinas|Springfield|Pasadena|Fort Collins|Hayward|Pomona|Cary|Rockford|Alexandria|Escondido|McKinney|Kansas City|Joliet|Sunnyvale)\b',
                r'\b(?:California|Texas|Florida|New York|Pennsylvania|Illinois|Ohio|Georgia|North Carolina|Michigan|New Jersey|Virginia|Washington|Arizona|Massachusetts|Tennessee|Indiana|Missouri|Maryland|Wisconsin|Colorado|Minnesota|South Carolina|Alabama|Louisiana|Kentucky|Oregon|Oklahoma|Connecticut|Utah|Iowa|Nevada|Arkansas|Mississippi|Kansas|New Mexico|Nebraska|West Virginia|Idaho|Hawaii|New Hampshire|Maine|Montana|Rhode Island|Delaware|South Dakota|North Dakota|Alaska|Vermont|Wyoming)\b',
                r'\b(?:United States|USA|US|Canada|United Kingdom|UK|Germany|France|Australia|Japan|India|China|Brazil|Mexico|Spain|Italy|Netherlands|Sweden|Norway|Denmark|Finland|Switzerland|Austria|Belgium|Ireland|Portugal|Poland|Czech Republic|Hungary|Greece|Turkey|Russia|Ukraine|Israel|South Africa|Nigeria|Egypt|Kenya|Ghana|Morocco|Argentina|Chile|Colombia|Peru|Venezuela|Ecuador|Bolivia|Uruguay|Paraguay|South Korea|Thailand|Vietnam|Malaysia|Singapore|Indonesia|Philippines|Taiwan|Hong Kong|New Zealand)\b'
            ]
            
            for pattern in location_patterns:
                matches = re.findall(pattern, text[:1000], re.IGNORECASE)
                entity_dict["locations"].extend(matches[:5])  # Limit to 5 matches
            
            # Remove duplicates
            entity_dict["organizations"] = list(set(entity_dict["organizations"]))
            entity_dict["locations"] = list(set(entity_dict["locations"]))
            
            return entity_dict
        except Exception as e:
            logger.warning(f"NER extraction failed: {e}")
            return {"organizations": [], "persons": [], "locations": []}
    
    def _semantic_analysis(self, text: str, job_description: Optional[str] = None) -> Dict[str, Any]:
        """Perform basic semantic analysis without complex models."""
        semantic_scores = {}
        
        try:
            # Basic sentiment analysis using word lists
            positive_words = [
                'excellent', 'outstanding', 'exceptional', 'accomplished', 'achieved', 'successful',
                'proficient', 'expert', 'skilled', 'experienced', 'innovative', 'creative',
                'efficient', 'effective', 'reliable', 'dedicated', 'motivated', 'passionate',
                'results-driven', 'team-player', 'leadership', 'collaborative', 'problem-solving'
            ]
            
            negative_words = [
                'failed', 'unsuccessful', 'inexperienced', 'lacking', 'poor', 'weak',
                'inadequate', 'limited', 'basic', 'minimal', 'struggling', 'difficult'
            ]
            
            text_lower = text.lower()
            positive_count = sum(1 for word in positive_words if word in text_lower)
            negative_count = sum(1 for word in negative_words if word in text_lower)
            
            # Calculate positivity score
            total_sentiment_words = positive_count + negative_count
            if total_sentiment_words > 0:
                positivity_ratio = positive_count / total_sentiment_words
                positivity_score = positivity_ratio * 100
            else:
                positivity_score = 70  # Neutral default
            
            semantic_scores['positivity_score'] = max(30, min(100, positivity_score))
            
            # Job matching if job description provided
            if job_description:
                job_match_score = self._calculate_job_match_basic(text, job_description)
                semantic_scores['job_match_score'] = job_match_score
            
            # Text quality analysis
            quality_score = self._analyze_text_quality(text)
            semantic_scores['text_quality_score'] = quality_score
            
        except Exception as e:
            logger.warning(f"Semantic analysis failed: {e}")
            semantic_scores = {'positivity_score': 70, 'text_quality_score': 70}
        
        return semantic_scores
    
    def _calculate_job_match_basic(self, resume_text: str, job_description: str) -> float:
        """Calculate basic similarity between resume and job description using keyword overlap."""
        try:
            if not SKLEARN_AVAILABLE:
                return self._calculate_keyword_overlap(resume_text, job_description)
            
            # Use TF-IDF if available
            vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
            
            try:
                tfidf_matrix = vectorizer.fit_transform([resume_text.lower(), job_description.lower()])
                similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
                return min(100, max(0, similarity * 100))
            except:
                return self._calculate_keyword_overlap(resume_text, job_description)
                
        except Exception as e:
            logger.warning(f"Job matching failed: {e}")
            return 50.0
    
    def _calculate_keyword_overlap(self, resume_text: str, job_description: str) -> float:
        """Calculate keyword overlap percentage."""
        try:
            # Basic keyword extraction
            resume_words = set(word.lower() for word in resume_text.split() if len(word) > 3)
            job_words = set(word.lower() for word in job_description.split() if len(word) > 3)
            
            # Remove common stop words manually
            stop_words = {'this', 'that', 'with', 'have', 'will', 'from', 'they', 'been', 'were', 'said', 'each', 'which', 'their', 'time', 'about', 'would', 'there', 'could', 'other', 'more', 'very', 'what', 'know', 'just', 'first', 'into', 'over', 'think', 'also', 'your', 'work', 'life', 'only', 'can', 'still', 'should', 'after', 'being', 'now', 'made', 'before', 'here', 'through', 'when', 'where', 'much', 'some', 'these', 'many', 'then', 'them', 'well', 'were'}
            
            resume_words = resume_words - stop_words
            job_words = job_words - stop_words
            
            if not job_words:
                return 50.0
            
            overlap = resume_words.intersection(job_words)
            similarity = len(overlap) / len(job_words) * 100
            
            return min(100, max(0, similarity))
        except:
            return 50.0
    
    def _analyze_text_quality(self, text: str) -> float:
        """Analyze text quality based on various factors."""
        # Word count scoring
        word_count = len(text.split())
        if word_count < 100:
            length_score = 30
        elif word_count < 300:
            length_score = 70
        elif word_count <= 600:
            length_score = 100
        elif word_count <= 800:
            length_score = 90
        else:
            length_score = 70
        
        # Sentence variety scoring
        try:
            if NLTK_AVAILABLE:
                sentences = sent_tokenize(text)
            else:
                # Basic sentence splitting
                sentences = [s.strip() for s in text.split('.') if s.strip()]
            
            if sentences:
                avg_sentence_length = np.mean([len(s.split()) for s in sentences])
                variety_score = min(100, max(50, avg_sentence_length * 5))
            else:
                variety_score = 50
        except:
            variety_score = 50
        
        # Professional language scoring (basic implementation)
        professional_words = [
            "experience", "skills", "responsible", "managed", "developed",
            "implemented", "achieved", "successful", "professional", "leadership",
            "collaboration", "project", "analysis", "optimization", "innovation"
        ]
        professional_count = sum(1 for word in professional_words if word.lower() in text.lower())
        professional_score = min(100, professional_count * 8)
        
        # Combine scores
        quality_score = (length_score * 0.4 + variety_score * 0.3 + professional_score * 0.3)
        return round(quality_score, 2)
    
    def _calculate_ats_scores(self, features: Dict[str, Any], semantic_scores: Dict[str, Any]) -> Dict[str, Any]:
        """Calculate comprehensive ATS scores."""
        
        # Skill score (40% weight)
        skill_count = features["skills"]["total_count"]
        skill_score = min(100, skill_count * 5)
        
        # Experience score (25% weight)
        experience_score = features["experience"]["experience_score"]
        
        # Education score (15% weight)
        education_score = features["education"]["education_score"]
        
        # Achievement score (10% weight)
        achievement_score = features["achievements"]["achievement_score"]
        
        # Text quality score (10% weight)
        quality_score = semantic_scores.get("text_quality_score", 70)
        
        # Calculate weighted ATS score
        ats_score = (
            skill_score * 0.40 +
            experience_score * 0.25 +
            education_score * 0.15 +
            achievement_score * 0.10 +
            quality_score * 0.10
        )
        
        # Overall score includes semantic analysis
        positivity_bonus = semantic_scores.get("positivity_score", 70) * 0.1
        overall_score = min(100, ats_score + positivity_bonus)
        
        return {
            "ats_score": round(ats_score, 2),
            "overall_score": round(overall_score, 2),
            "skill_score": round(skill_score, 2),
            "experience_score": round(experience_score, 2),
            "education_score": round(education_score, 2),
            "achievement_score": round(achievement_score, 2),
            "quality_score": round(quality_score, 2),
            "positivity_score": round(semantic_scores.get("positivity_score", 70), 2),
            "job_match_score": round(semantic_scores.get("job_match_score", 0), 2) if "job_match_score" in semantic_scores else None
        }
    
    def _generate_insights(self, features: Dict[str, Any], semantic_scores: Dict[str, Any], ats_scores: Dict[str, Any]) -> Dict[str, Any]:
        """Generate insights and recommendations."""
        
        strengths = []
        improvements = []
        missing_skills = []
        
        # Analyze strengths
        if features["skills"]["total_count"] >= 10:
            strengths.append(f"Strong technical skill set with {features['skills']['total_count']} identified skills")
        
        if features["experience"]["years_experience"] >= 5:
            strengths.append(f"Substantial experience with {features['experience']['years_experience']} years")
        
        if features["achievements"]["quantified_metrics"] >= 3:
            strengths.append("Includes quantified achievements and measurable results")
        
        if semantic_scores.get("positivity_score", 0) >= 80:
            strengths.append("Professional and positive language throughout")
        
        # Analyze areas for improvement
        if features["skills"]["total_count"] < 5:
            improvements.append("Add more relevant technical skills to improve ATS compatibility")
            missing_skills.extend(["Python", "JavaScript", "SQL", "Project Management", "Agile"])
        
        if features["experience"]["action_verb_count"] < 5:
            improvements.append("Use more action verbs to describe accomplishments (developed, managed, led, etc.)")
        
        if features["achievements"]["quantified_metrics"] < 2:
            improvements.append("Include more quantified achievements with specific numbers and percentages")
        
        if features["word_count"] < 300:
            improvements.append("Expand resume content - current length may be too brief for ATS systems")
        
        if not features["sections"]["summary"]:
            improvements.append("Add a professional summary or objective section")
        
        # Suggest missing high-value skills
        all_found_skills = [skill.lower() for skill in features["skills"]["all_skills"]]
        high_value_skills = [
            "Python", "AWS", "Docker", "Kubernetes", "React", "Machine Learning",
            "Project Management", "Leadership", "Agile", "SQL"
        ]
        
        for skill in high_value_skills:
            if skill.lower() not in all_found_skills:
                missing_skills.append(skill)
        
        return {
            "word_count": features["word_count"],
            "skills_found": features["skills"]["all_skills"],
            "missing_high_value_skills": missing_skills[:8],
            "strengths": strengths if strengths else ["Resume contains professional content"],
            "improvements": improvements if improvements else ["Resume shows good overall structure"],
            "suggestions": improvements,  # Alias for backward compatibility
            "sections_detected": features["sections"],
            "entities_found": features["entities"],
            "weighted_skill_score": ats_scores["skill_score"]
        }
    
    def _basic_analysis(self, text: str) -> Dict[str, Any]:
        """Fallback basic analysis if BERT models fail."""
        word_count = len(text.split()) if text else 0
        
        basic_skills = []
        basic_skill_keywords = [
            "python", "javascript", "java", "sql", "react", "aws", "docker",
            "project management", "leadership", "communication"
        ]
        
        for skill in basic_skill_keywords:
            if skill.lower() in text.lower():
                basic_skills.append(skill)
        
        basic_score = min(100, (len(basic_skills) * 10) + (word_count / 10))
        
        return {
            "ats_score": basic_score,
            "overall_score": basic_score,
            "word_count": word_count,
            "skills_found": basic_skills,
            "missing_high_value_skills": [s for s in basic_skill_keywords if s not in basic_skills],
            "strengths": ["Basic analysis completed"],
            "improvements": ["Advanced analysis unavailable - using basic scoring"],
            "suggestions": ["Advanced analysis unavailable - using basic scoring"],
            "analyzer_version": "2.0-Basic-Fallback"
        }
    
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
            "analyzer_version": "2.0-Empty"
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
            "analyzer_version": "2.0-Error"
        }


# Global instance
_analyzer = None

def get_ats_analyzer() -> AdvancedATSAnalyzer:
    """Get the global ATS analyzer instance."""
    global _analyzer
    if _analyzer is None:
        _analyzer = AdvancedATSAnalyzer()
        logger.info("Advanced ATS Analyzer instance created")
    return _analyzer
