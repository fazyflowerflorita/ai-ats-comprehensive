from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models, schemas
from ..services.auth import get_current_user

router = APIRouter()

@router.post("", response_model=schemas.CandidateRead)
def create(candidate: schemas.CandidateCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    existing = db.query(models.Candidate).filter(models.Candidate.email == candidate.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email exists")
    obj = models.Candidate(name=candidate.name, email=candidate.email, phone=candidate.phone, resume_text=candidate.resume_text or "", skills=candidate.skills)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

@router.get("", response_model=list[schemas.CandidateRead])
def list_all(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.Candidate).order_by(models.Candidate.id.desc()).all()
