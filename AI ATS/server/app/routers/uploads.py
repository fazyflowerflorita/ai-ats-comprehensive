from fastapi import APIRouter, Depends, HTTPException, File, UploadFile, BackgroundTasks
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models, schemas
from ..config import settings
from ..services.parsing import parse_resume_text
from ..utils.storage import upload_file_to_s3
from ..services.auth import get_current_user
from ..services.matching import score_candidate

router = APIRouter()

def process_resume_and_update_candidate(candidate_id: int, content: str, db_session: Session):
    data = parse_resume_text(content)
    candidate = db_session.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
    if candidate:
        candidate.resume_text = content
        candidate.email = data.get("email", candidate.email)
        candidate.phone = data.get("phone", candidate.phone)
        candidate.skills = list(set((candidate.skills or []) + (data.get("skills", []))))
        db_session.commit()
        
        # Trigger re-scoring for all candidate's applications
        apps = db_session.query(models.Application).filter(models.Application.candidate_id == candidate_id).all()
        for app in apps:
            job = db_session.query(models.Job).filter(models.Job.id == app.job_id).first()
            if job:
                app.score = score_candidate(candidate.skills, job.skills)
        db_session.commit()

@router.post("/upload-resume")
async def upload_resume(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    candidate_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    content_bytes = await file.read()
    # Simple text extraction for now
    text_content = content_bytes.decode('utf-8', errors='ignore') 
    
    filename = f"resumes/{current_user.id}_{file.filename}"
    url = upload_file_to_s3(content_bytes, filename)
    
    if not url:
        raise HTTPException(status_code=500, detail="Failed to upload file to storage")
        
    if candidate_id:
        candidate = db.query(models.Candidate).filter(models.Candidate.id == candidate_id).first()
        if candidate:
            candidate.resume_url = url
            db.commit()
            background_tasks.add_task(process_resume_and_update_candidate, candidate_id, text_content, db)
            
    return {"url": url, "candidate_id": candidate_id}

@router.post("/bulk-candidates")
def bulk_candidates(payload: schemas.BulkCandidates, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    n = len(payload.items)
    if n > settings.bulk_upload_max_items:
        raise HTTPException(status_code=400, detail=f"Bulk upload exceeds limit {settings.bulk_upload_max_items}")
    created = 0
    skipped = 0
    for item in payload.items:
        existing = db.query(models.Candidate).filter(models.Candidate.email == item.email).first()
        if existing:
            skipped += 1
            continue
        obj = models.Candidate(name=item.name, email=item.email, phone=item.phone, resume_text=item.resume_text or "", skills=item.skills)
        db.add(obj)
        created += 1
    db.commit()
    return {"created": created, "skipped": skipped, "limit": settings.bulk_upload_max_items}

@router.post("/parse-resume")
def parse_resume(text: str, known_skills: list[str] | None = None, current_user: models.User = Depends(get_current_user)):
    data = parse_resume_text(text, known_skills or [])
    return data
