from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models
from ..services.auth import get_current_user

router = APIRouter()

@router.get("/applications")
def applications(detail_level: str = Query(default="summary"), db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    apps = db.query(models.Application).all()
    rows = []
    for a in apps:
        if detail_level == "detailed":
            rows.append({
                "id": a.id,
                "candidate": a.candidate.name if a.candidate else "",
                "job": a.job.title if a.job else "",
                "score": a.score,
                "status": a.status
            })
        else:
            rows.append({
                "id": a.id,
                "score": a.score,
                "status": a.status
            })
    return {"detail_level": detail_level, "items": rows}
