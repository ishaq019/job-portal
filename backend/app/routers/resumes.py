from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query, Response
from sqlalchemy.orm import Session
from typing import List, Any, Dict, Optional, cast
import shutil
import os
import logging
from pathlib import Path

from app.database import get_db
from app.schemas.schemas import ResumeResponse, ResumeTextInput
from app.models.models import Resume, User
from app.core.security import get_current_user
from app.ml.simple_ats_analyzer import get_ats_analyzer

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/upload", response_model=ResumeResponse)
async def upload_resume(
    file: UploadFile = File(...),
    is_primary: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Upload a resume file."""
    logger.info(f"Upload request from user {current_user.id} for file: {file.filename}, content_type: {file.content_type}")
    
    # Validate file type
    allowed_types = [
        "application/pdf",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
    ]
    if file.content_type not in allowed_types:
        logger.warning(f"Invalid file type: {file.content_type}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Only PDF, DOC, DOCX, and TXT files are allowed.",
        )

    # Create upload directory
    upload_dir = Path("uploads/resumes")
    upload_dir.mkdir(parents=True, exist_ok=True)

    # Generate unique filename & path
    file_name = file.filename or "uploaded_resume"
    unique_filename = f"{current_user.id}_{file_name}"
    file_path = upload_dir / unique_filename

    # Save file to disk
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        logger.info(f"File saved successfully to {file_path}")
    except Exception as e:  # pragma: no cover - IO failure
        logger.error(f"Failed to save file {file_path}: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to save file: {e}",
        )

    # File size
    try:
        file_size = os.path.getsize(file_path)
        logger.info(f"File size: {file_size} bytes")
    except OSError as e:
        logger.error(f"Failed to get file size for {file_path}: {e}")
        file_size = 0

    # Extract text with improved error handling and logging
    extracted_text: str = ""
    extraction_issue: Optional[str] = None
    suffix = (file.filename or "").rsplit(".", 1)[-1].lower()
    logger.info(f"Starting text extraction for file: {file.filename}, suffix: {suffix}")
    
    try:
        if suffix == "pdf":
            logger.info("Attempting PDF extraction with PyPDF2...")
            try:
                from PyPDF2 import PdfReader  # type: ignore

                with open(file_path, "rb") as pdf_f:  # type: ignore
                    reader = PdfReader(pdf_f)  # type: ignore
                    pages: list[str] = []
                    
                    # Get pages with better error handling
                    try:
                        pdf_pages = reader.pages  # type: ignore[attr-defined]
                        logger.info(f"PDF has {len(pdf_pages)} pages")
                    except Exception as e:
                        logger.warning(f"Could not get PDF pages: {e}")
                        pdf_pages = []  # type: ignore
                    
                    # Extract text from each page
                    for i, p in enumerate(pdf_pages[:20]):  # type: ignore[index]
                        try:  # type: ignore[attr-defined]
                            text_piece = p.extract_text()  # type: ignore[attr-defined]
                            if text_piece and text_piece.strip():
                                pages.append(str(text_piece))
                                logger.debug(f"Page {i+1}: extracted {len(text_piece)} characters")
                            else:
                                pages.append("")
                                logger.debug(f"Page {i+1}: no text extracted")
                        except Exception as e:
                            logger.warning(f"Page {i+1} extraction failed: {e}")
                            pages.append("")
                    
                    extracted_text = "\n".join([p for p in pages if p.strip()])
                    logger.info(f"PyPDF2 extracted {len(extracted_text)} characters total")
                    
            except Exception as e:  # primary extractor failed
                extraction_issue = f"PyPDF2 failed: {e}"
                logger.warning(f"PyPDF2 extraction failed: {e}")
            
            # Fallback to pdfminer if PyPDF2 failed or extracted no text
            if not extracted_text.strip():
                logger.info("Attempting pdfminer fallback...")
                try:
                    from pdfminer.high_level import extract_text  # type: ignore

                    fallback_text = extract_text(str(file_path))
                    if fallback_text:
                        extracted_text = str(fallback_text)
                        logger.info(f"pdfminer extracted {len(extracted_text)} characters")
                    else:
                        logger.warning("pdfminer returned empty text")
                        
                except ImportError:
                    extraction_issue = extraction_issue or "pdfminer not available for fallback"
                    logger.error("pdfminer not installed for PDF fallback")
                except Exception as e:
                    extraction_issue = extraction_issue or f"pdfminer fallback failed: {e}"
                    logger.error(f"pdfminer fallback failed: {e}")
            
            # Final fallback: Try reading as binary and look for text patterns
            if not extracted_text.strip():
                logger.info("Attempting binary text extraction as last resort...")
                try:
                    with open(file_path, "rb") as f:
                        binary_content = f.read()
                    
                    # Try to find text in the binary content
                    # Look for common patterns that might indicate readable text
                    try:
                        # Try UTF-8 decoding with error handling
                        potential_text = binary_content.decode('utf-8', errors='ignore')
                        # Filter out non-printable characters and keep reasonable text
                        import re
                        text_lines: List[str] = []
                        for line in potential_text.split('\n'):
                            # Keep lines that have reasonable text (letters, numbers, common punctuation)
                            if re.search(r'[a-zA-Z]{3,}', line) and len(line.strip()) > 2:
                                text_lines.append(str(line.strip()))
                    
                        
                        if text_lines:
                            extracted_text = '\n'.join([str(line) for line in text_lines])
                            logger.info(f"Binary extraction found {len(extracted_text)} characters")
                        else:
                            logger.warning("Binary extraction found no readable text")
                            
                    except Exception as e:
                        logger.error(f"Binary extraction failed: {e}")
                        
                except Exception as e:
                    logger.error(f"Binary fallback failed: {e}")
                    
            # If still no text, this might be a scanned/image PDF
            if not extracted_text.strip():
                extraction_issue = extraction_issue or "PDF appears to be scanned/image-based - no text extractable"
                logger.error("All extraction methods failed - likely scanned/image PDF")
        elif suffix == "docx":
            try:
                import docx  # type: ignore

                doc = docx.Document(str(file_path))  # type: ignore
                parts: list[str] = []
                for para in getattr(doc, "paragraphs", []) or []:  # type: ignore
                    t = str(getattr(para, "text", "") or "").strip()
                    if t:
                        parts.append(t)
                extracted_text = "\n".join(parts)
            except Exception as e:  # pragma: no cover
                extraction_issue = f"docx parse failed: {e}"
        else:  # plain text
            try:
                content = file_path.read_bytes()
                if b"\x00" not in content:  # rudimentary binary check
                    try:
                        extracted_text = content.decode("utf-8", errors="ignore")
                    except Exception:
                        extracted_text = content.decode("latin-1", errors="ignore")
            except Exception as e:  # pragma: no cover
                extraction_issue = f"text read failed: {e}"
    except Exception as e:  # pragma: no cover
        extraction_issue = extraction_issue or f"generic extraction failure: {e}"
        logger.error(f"Generic extraction failure: {e}")

    # Normalize text with better logging
    logger.info(f"Raw extracted text length: {len(extracted_text)} characters")
    if extracted_text:
        raw_lines = [ln.rstrip() for ln in extracted_text.splitlines()]
        cleaned = [ln for ln in raw_lines if ln.strip()]
        extracted_text = "\n".join(cleaned)[:20000]
        logger.info(f"After normalization: {len(extracted_text)} characters, {len(cleaned)} lines")
    
    word_count_preview = len(extracted_text.split()) if extracted_text else 0
    if word_count_preview == 0:
        extraction_issue = extraction_issue or "no_text_extracted"
        logger.warning(f"NO TEXT EXTRACTED from {file.filename} - this will cause 0% ATS scores!")
    
    # Log detailed extraction results
    logger.info(
        "Upload extraction summary: user=%s file=%s size=%s words=%s chars=%s issue=%s",
        current_user.id,
        file.filename,
        file_size,
        word_count_preview,
        len(extracted_text),
        extraction_issue,
    )
    
    # Log a sample of the extracted text for debugging
    if extracted_text:
        sample_text = extracted_text[:200].replace('\n', ' ').replace('\r', ' ')
        logger.info(f"Text sample: {sample_text!r}")
    else:
        logger.error("❌ CRITICAL: No text was extracted - this explains 0% ATS scores!")

    # Create DB record
    db_resume = Resume(
        filename=file.filename,
        file_path=str(file_path),
        file_size=file_size,
        file_type=file.content_type,
        extracted_text=extracted_text,
        is_primary=is_primary,
        user_id=current_user.id,
    )
    db.add(db_resume)
    db.commit()
    db.refresh(db_resume)

    # Ensure primary if none exists
    try:
        from app.models.models import Resume as _R

        existing_primary = (
            db.query(_R)
            .filter(_R.user_id == current_user.id, _R.is_primary == True)  # noqa: E712
            .first()
        )
        if not existing_primary:
            setattr(db_resume, "is_primary", True)
            db.commit(); db.refresh(db_resume)
    except Exception:
        db.rollback()

    # Optional pre-analysis using new BERT-based ATS analyzer
    try:
        analyzer = get_ats_analyzer()
        logger.info(f"Running advanced ATS analysis on {len(extracted_text)} characters of text")
        
        base_analysis = analyzer.analyze_resume(extracted_text)
        wc_val = base_analysis.get("word_count")
        wc = wc_val if isinstance(wc_val, int) else word_count_preview
        
        logger.info(f"Analysis results: word_count={wc}, ats_score={base_analysis.get('ats_score', 0)}")
        
        if wc == 0 and extraction_issue:
            # Handle extraction failure case
            logger.warning(f"Analysis on empty text due to extraction issue: {extraction_issue}")
            base_analysis["extraction_issue"] = extraction_issue
            base_analysis["ats_score"] = 0
            base_analysis["overall_score"] = 0
            base_analysis["improvements"] = [
                f"❌ Resume text extraction failed: {extraction_issue}",
                "📄 If this is a PDF, try converting to DOCX or uploading as plain text",
                "🖼️ Scanned image PDFs cannot be processed - use OCR software first",
                "🔒 Password-protected or encrypted PDFs cannot be read"
            ] + base_analysis.get("improvements", [])
            base_analysis["strengths"] = ["File uploaded successfully"]
        else:
            # Store the advanced analysis results
            ats_score = base_analysis.get("ats_score", 0)
            setattr(db_resume, "ats_score", ats_score)
            logger.info(f"Advanced ATS analysis completed: ATS score = {ats_score}")
        
        setattr(db_resume, "analysis_result", base_analysis)
        setattr(db_resume, "extracted_text", extracted_text)
        db.commit(); db.refresh(db_resume)
        
    except Exception as e:  # pragma: no cover
        logger.error(f"Advanced ATS analysis failed: {e}")
        # Store a basic error analysis
        error_analysis: Dict[str, Any] = {
            "ats_score": 0,
            "overall_score": 0,
            "word_count": word_count_preview,
            "extraction_issue": extraction_issue,
            "analysis_error": str(e),
            "improvements": [
                f"❌ Advanced analysis failed: {e}",
                "📄 Try uploading a different file format (DOCX or TXT)",
                "🔧 Contact support if the issue persists"
            ],
            "strengths": [],
            "skills_found": [],
            "missing_high_value_skills": [],
            "analyzer_version": "2.0-Error"
        }
        setattr(db_resume, "analysis_result", error_analysis)
        setattr(db_resume, "ats_score", 0)
        db.commit(); db.refresh(db_resume)

    return db_resume

@router.get("/", response_model=List[ResumeResponse])
async def get_my_resumes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get all resumes for the current user."""
    resumes = db.query(Resume).filter(Resume.user_id == current_user.id).all()
    return resumes

@router.get("/{resume_id}", response_model=ResumeResponse)
async def get_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Get a specific resume."""
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    return resume

@router.post("/{resume_id}/analyze")
async def analyze_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    debug: bool = Query(False, description="Return detailed sub-scores & section flags")
)-> Dict[str, Any]:
    """Analyze a resume."""
    logger.info(f"Analysis request from user {current_user.id} for resume {resume_id}, debug={debug}")
    
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        logger.warning(f"Resume {resume_id} not found for user {current_user.id}")
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Get advanced ATS analyzer
    analyzer = get_ats_analyzer()
    
    # Analyze resume using BERT-based system
    analysis_result = analyzer.analyze_resume(resume.extracted_text if isinstance(resume.extracted_text, str) else "")

    # Persist structured JSON back to resume (ORM vs raw SQL preserves JSON type)
    try:
        resume.analysis_result = analysis_result  # type: ignore
        resume.ats_score = analysis_result.get("ats_score")  # type: ignore
        db.add(resume)
        db.commit()
        db.refresh(resume)
    except Exception as e:  # pragma: no cover
        logger.warning("Analysis persistence failed: %s", e)
        db.rollback()
    
    # Build keywords breakdown
    present_keywords = analysis_result.get("skills_found", [])
    missing_keywords = analysis_result.get("missing_high_value_skills", [])
    # Explicit construction for pydantic clarity
    score_val = analysis_result.get("overall_score", analysis_result.get("ats_score", 0))
    strengths_val = analysis_result.get("strengths", []) or ["Clear baseline"]
    improvements_val = analysis_result.get("improvements", []) or analysis_result.get("suggestions", [])
    keywords_val = {"present": present_keywords, "missing": missing_keywords}
    ats_val = analysis_result.get("ats_score", 0)
    skill_score = analysis_result.get("skill_score") if debug else None
    action_score = analysis_result.get("action_score") if debug else None
    metrics_score = analysis_result.get("metrics_score") if debug else None
    structure_score = analysis_result.get("structure_score") if debug else None
    length_score = analysis_result.get("length_score") if debug else None
    sections_detected = analysis_result.get("sections_detected") if debug else None
    try:
        import logging
        logging.getLogger(__name__).info(
            "Resume %s analysis: wc=%s overall=%.1f ats=%.1f skills=%s actions=%s metrics=%s sections=%s", 
            resume_id,
            analysis_result.get("word_count"),
            analysis_result.get("overall_score", 0.0),
            analysis_result.get("ats_score", 0.0),
            analysis_result.get("skill_score"),
            analysis_result.get("action_score"),
            analysis_result.get("metrics_score"),
            analysis_result.get("structure_score"),
        )
    except Exception:
        pass
    return {
        "score": score_val,
        "strengths": strengths_val,
        "improvements": improvements_val,
        "keywords": keywords_val,
        "ats_compatibility": ats_val,
        "suggestions": analysis_result.get("suggestions", []),
        "missing_high_value_skills": analysis_result.get("missing_high_value_skills"),
        "skills_found": analysis_result.get("skills_found"),
        "word_count": analysis_result.get("word_count"),
        "weighted_skill_score": analysis_result.get("weighted_skill_score"),
        "overall_score": analysis_result.get("overall_score"),
        "ats_score": analysis_result.get("ats_score"),
        "skill_score": skill_score,
        "action_score": action_score,
        "metrics_score": metrics_score,
        "structure_score": structure_score,
        "length_score": length_score,
    "sections_detected": sections_detected,
    "extraction_issue": analysis_result.get("extraction_issue"),
    }

@router.post("/analyze-text")
async def analyze_raw_text(payload: ResumeTextInput) -> Dict[str, Any]:
    """Analyze raw pasted resume text using advanced BERT-based system (no persistence)."""
    analyzer = get_ats_analyzer()
    result = analyzer.analyze_resume(payload.text or "")
    # Build response similar to file-based endpoint
    score_val = result.get("overall_score", result.get("ats_score", 0))
    return {
        "score": score_val,
        "strengths": result.get("strengths", []) or ["Clear baseline"],
        "improvements": result.get("improvements", []) or result.get("suggestions", []),
        "keywords": {
            "present": result.get("skills_found", []),
            "missing": result.get("missing_high_value_skills", []),
        },
        "ats_compatibility": result.get("ats_score", 0),
        "suggestions": result.get("suggestions", []),
        "missing_high_value_skills": result.get("missing_high_value_skills"),
        "skills_found": result.get("skills_found"),
        "word_count": result.get("word_count"),
        "weighted_skill_score": result.get("weighted_skill_score"),
        "overall_score": result.get("overall_score"),
        "ats_score": result.get("ats_score"),
        "skill_score": result.get("skill_score") if payload.debug else None,
        "action_score": result.get("action_score") if payload.debug else None,
        "metrics_score": result.get("metrics_score") if payload.debug else None,
        "structure_score": result.get("structure_score") if payload.debug else None,
        "length_score": result.get("length_score") if payload.debug else None,
    "sections_detected": result.get("sections_detected") if payload.debug else None,
    "extraction_issue": result.get("extraction_issue"),
    }

@router.delete("/{resume_id}")
async def delete_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Delete a resume."""
    resume = db.query(Resume).filter(
        Resume.id == resume_id,
        Resume.user_id == current_user.id
    ).first()
    
    if not resume:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Resume not found"
        )
    
    # Delete file
    try:
        file_path = str(resume.file_path) if isinstance(resume.file_path, str) else None
        if file_path and os.path.exists(file_path):
            os.remove(file_path)
    except Exception:
        pass  # Continue even if file deletion fails
    
    # Delete database record
    db.delete(resume)
    db.commit()
    
    return {"message": "Resume deleted successfully"}

from pydantic import BaseModel

class PrimaryResumeResponse(BaseModel):
    message: str
    resume_id: int

@router.post("/{resume_id}/primary", response_model=PrimaryResumeResponse)
async def set_primary_resume(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Set a resume as primary."""
    from app.models.models import Resume as _R
    resume = db.query(_R).filter(_R.id == resume_id, _R.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")
    try:
        # Clear other primaries
        db.query(_R).filter(_R.user_id == current_user.id, _R.id != resume_id).update({"is_primary": False})
        setattr(resume, 'is_primary', True)
        db.commit()
        db.refresh(resume)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to set primary: {e}")
    return PrimaryResumeResponse(message="Primary resume updated", resume_id=resume_id)

@router.get("/{resume_id}/report", response_class=Response)
async def download_resume_report(
    resume_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """Generate a detailed PDF report for the resume analysis on the fly."""
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found")

    import json as _json
    raw = getattr(resume, 'analysis_result', None)
    analysis: Dict[str, Any] = {}
    if raw:
        try:
            if isinstance(raw, dict):
                analysis = cast(Dict[str, Any], raw)
            elif isinstance(raw, str):
                analysis = cast(Dict[str, Any], _json.loads(raw))
        except Exception:
            analysis = {}
    if not analysis:
        analyzer = get_ats_analyzer()
        extracted = resume.extracted_text if isinstance(resume.extracted_text, str) else ""
        analysis = analyzer.analyze_resume(extracted)

    # Prepare shared values
    strengths = list(cast(List[str], analysis.get('strengths', []) or []))
    improvements = list(cast(List[str], analysis.get('improvements', []) or analysis.get('suggestions', []) or []))
    present = list(cast(List[str], analysis.get('skills_found', []) or []))
    missing = list(cast(List[str], analysis.get('missing_high_value_skills', []) or []))

    pdf_bytes: bytes
    try:
        from fpdf import FPDF  # type: ignore
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()
        pdf.set_font("Helvetica", 'B', 16)
        pdf.cell(0, 10, "Resume Analysis Report", ln=1)
        pdf.set_font("Helvetica", size=11)
        pdf.cell(0, 8, f"Filename: {resume.filename}", ln=1)
        pdf.cell(0, 8, f"Overall Score: {analysis.get('overall_score', analysis.get('ats_score', 0))}", ln=1)
        pdf.cell(0, 8, f"ATS Score: {analysis.get('ats_score', 0)}", ln=1)
        pdf.cell(0, 8, f"Word Count: {analysis.get('word_count', 0)}", ln=1)
        for label in ["skill","action","metrics","structure","length"]:
            key = f"{label}_score"
            if key in analysis:
                pdf.cell(0, 7, f"{label.title()} Score: {analysis.get(key)}", ln=1)
        # Strengths
        pdf.ln(3)
        pdf.set_font("Helvetica", 'B', 13)
        pdf.cell(0, 8, "Strengths", ln=1)
        pdf.set_font("Helvetica", size=11)
        for s in strengths:
            pdf.multi_cell(0, 6, f"• {s}")  # type: ignore[arg-type]
        # Improvements
        pdf.ln(2)
        pdf.set_font("Helvetica", 'B', 13)
        pdf.cell(0, 8, "Areas for Improvement", ln=1)
        pdf.set_font("Helvetica", size=11)
        for s in improvements:
            pdf.multi_cell(0, 6, f"• {s}")  # type: ignore[arg-type]
        # Skills overview
        pdf.ln(2)
        pdf.set_font("Helvetica", 'B', 13)
        pdf.cell(0, 8, "Skills Overview", ln=1)
        pdf.set_font("Helvetica", size=11)
        pdf.multi_cell(0, 6, f"Present ({len(present)}): {', '.join(present[:50])}")  # type: ignore[arg-type]
        if missing:
            pdf.multi_cell(0, 6, f"Missing High-Value: {', '.join(missing[:50])}")  # type: ignore[arg-type]
        pdf_bytes = bytes(pdf.output(dest='S').encode('latin-1'))  # type: ignore
    except Exception:
        # Plain text fallback
        lines = [
            "Resume Analysis Report",
            f"Filename: {resume.filename}",
            f"Overall Score: {analysis.get('overall_score', analysis.get('ats_score', 0))}",
            f"ATS Score: {analysis.get('ats_score', 0)}",
            f"Word Count: {analysis.get('word_count', 0)}",
            "Strengths:", *[f" - {s}" for s in strengths],
            "Improvements:", *[f" - {s}" for s in improvements],
            "Skills Present:", ", ".join(present[:50]),
            "Missing High-Value:", ", ".join(missing[:50])
        ]
        pdf_bytes = "\n".join(lines).encode('utf-8')
        return Response(content=pdf_bytes, media_type='text/plain', headers={
            'Content-Disposition': f'attachment; filename="resume_report_{resume_id}.txt"'
        })
    return Response(content=pdf_bytes, media_type='application/pdf', headers={
        'Content-Disposition': f'attachment; filename="resume_report_{resume_id}.pdf"'
    })
