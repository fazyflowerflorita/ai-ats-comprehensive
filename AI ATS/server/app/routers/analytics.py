from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..db import get_db
from .. import models
from ..services.auth import get_current_user, check_role

router = APIRouter()

@router.get("/pipeline-by-job")
def pipeline_by_job(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(check_role(["admin", "recruiter", "hiring_manager"]))
):
    results = db.query(
        models.Job.title,
        models.Application.status,
        func.count(models.Application.id)
    ).join(models.Application, models.Job.id == models.Application.job_id)\
     .group_by(models.Job.id, models.Application.status)\
     .all()
     
    data = {}
    for title, status, count in results:
        if title not in data:
            data[title] = {}
        data[title][status] = count
    return data

@router.get("/pipeline-by-recruiter")
def pipeline_by_recruiter(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(check_role(["admin"]))
):
    results = db.query(
        models.User.username,
        models.Application.status,
        func.count(models.Application.id)
    ).join(models.Application, models.User.id == models.Application.recruiter_id)\
     .group_by(models.User.id, models.Application.status)\
     .all()
     
    data = {}
    for username, status, count in results:
        if username not in data:
            data[username] = {}
        data[username][status] = count
    return data

@router.get("/overall-stats")
def overall_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(check_role(["admin", "recruiter"]))
):
    total_candidates = db.query(func.count(models.Candidate.id)).scalar()
    total_jobs = db.query(func.count(models.Job.id)).scalar()
    total_applications = db.query(func.count(models.Application.id)).scalar()
    avg_score = db.query(func.avg(models.Application.score)).scalar()
    
    return {
        "total_candidates": total_candidates,
        "total_jobs": total_jobs,
        "total_applications": total_applications,
        "average_match_score": round(avg_score or 0.0, 2)
    }
