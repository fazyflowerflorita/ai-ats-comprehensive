from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models, schemas
from ..services.auth import get_current_user

router = APIRouter()

@router.post("/templates", response_model=schemas.ScorecardTemplateRead)
def create_template(payload: schemas.ScorecardTemplateCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    existing = db.query(models.ScorecardTemplate).filter(models.ScorecardTemplate.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Template exists")
    t = models.ScorecardTemplate(name=payload.name)
    db.add(t)
    db.flush()
    for it in payload.items:
        db.add(models.ScorecardItemTemplate(template_id=t.id, label=it.label, weight=it.weight, scale_max=it.scale_max))
    db.commit()
    db.refresh(t)
    return t

@router.get("/templates", response_model=list[schemas.ScorecardTemplateRead])
def list_templates(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.ScorecardTemplate).all()

@router.post("/applications/{application_id}/init")
def init_scorecard(application_id: int, template_id: int, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    app = db.query(models.Application).get(application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    t = db.query(models.ScorecardTemplate).get(template_id)
    if not t:
        raise HTTPException(status_code=404, detail="Template not found")
    sc = models.Scorecard(application_id=application_id, template_id=template_id, total=0.0, finalized=False)
    db.add(sc)
    db.flush()
    for it in t.items:
        db.add(models.ScorecardItem(scorecard_id=sc.id, label=it.label, weight=it.weight, scale_max=it.scale_max, value=0.0))
    db.commit()
    return {"scorecard_id": sc.id}

@router.post("/scorecards/{scorecard_id}/score")
def score(scorecard_id: int, values: dict[str, float], db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    sc = db.query(models.Scorecard).get(scorecard_id)
    if not sc:
        raise HTTPException(status_code=404, detail="Scorecard not found")
    items = db.query(models.ScorecardItem).filter(models.ScorecardItem.scorecard_id == scorecard_id).all()
    total = 0.0
    for it in items:
        if it.label in values:
            v = float(values[it.label])
            if v < 0:
                v = 0
            if v > it.scale_max:
                v = it.scale_max
            it.value = v
        total += (it.value / it.scale_max) * it.weight
    sc.total = round(total, 4)
    db.commit()
    return {"total": sc.total}
