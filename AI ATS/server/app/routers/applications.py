from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models, schemas
from ..services.matching import score_candidate
from ..services.auth import get_current_user, check_role

router = APIRouter()

@router.post("", response_model=schemas.ApplicationRead)
def create_application(
    payload: schemas.ApplicationCreate, 
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    candidate = db.query(models.Candidate).filter(models.Candidate.id == payload.candidate_id).first()
    job = db.query(models.Job).filter(models.Job.id == payload.job_id).first()
    
    if not candidate or not job:
        raise HTTPException(status_code=404, detail="Candidate or Job not found")
    
    # Check if application already exists
    existing = db.query(models.Application).filter(
        models.Application.candidate_id == payload.candidate_id,
        models.Application.job_id == payload.job_id
    ).first()
    if existing:
        return existing
        
    # Create application with initial score
    score = score_candidate(candidate.skills or [], job.skills or [])
    new_app = models.Application(
        candidate_id=payload.candidate_id,
        job_id=payload.job_id,
        score=score,
        status="applied"
    )
    db.add(new_app)
    db.commit()
    db.refresh(new_app)
    
    return new_app

@router.get("", response_model=list[schemas.ApplicationRead])
def list_applications(
    job_id: int | None = None,
    candidate_id: int | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Application)
    if job_id:
        query = query.filter(models.Application.job_id == job_id)
    if candidate_id:
        query = query.filter(models.Application.candidate_id == candidate_id)
    return query.order_by(models.Application.score.desc()).all()

@router.get("/{application_id}", response_model=schemas.ApplicationRead)
def get_application(
    application_id: int, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    app = db.query(models.Application).filter(models.Application.id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    return app

@router.patch("/{application_id}/status")
def update_status(
    application_id: int, 
    status: str, 
    db: Session = Depends(get_db),
    current_user: models.User = Depends(check_role(["admin", "recruiter"]))
):
    app = db.query(models.Application).filter(models.Application.id == application_id).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    app.status = status
    db.commit()
    return {"status": "updated"}
