from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models
from ..utils.exporters import export_csv, export_xlsx, export_pdf
from ..services.auth import get_current_user

router = APIRouter()

@router.get("/candidates")
def export_candidates(fmt: str = Query(default="csv"), db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    rows = []
    for c in db.query(models.Candidate).all():
        rows.append({"id": c.id, "name": c.name, "email": c.email, "phone": c.phone or "", "skills": ", ".join(c.skills or [])})
    if fmt == "csv":
        return export_csv(rows, "candidates")
    if fmt == "xlsx":
        return export_xlsx(rows, "candidates")
    if fmt == "pdf":
        return export_pdf(rows, "candidates")
    raise HTTPException(status_code=400, detail="Unsupported format")
