from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models, schemas
from ..services.matching import score_candidate
from ..services.auth import get_current_user

router = APIRouter()

@router.post("", response_model=schemas.JobRead)
def create(job: schemas.JobCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    obj = models.Job(title=job.title, description=job.description or "", skills=job.skills)
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj

@router.get("", response_model=list[schemas.JobRead])
def list_all(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.Job).order_by(models.Job.id.desc()).all()

@router.get("/{job_id}/match")
def match(job_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    job = db.query(models.Job).get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    rows = []
    for c in db.query(models.Candidate).all():
        s = score_candidate(c.skills or [], job.skills or [])
        rows.append({"candidate_id": c.id, "candidate_name": c.name, "score": s})
    rows.sort(key=lambda x: x["score"], reverse=True)
    return {"job_id": job_id, "matches": rows}
