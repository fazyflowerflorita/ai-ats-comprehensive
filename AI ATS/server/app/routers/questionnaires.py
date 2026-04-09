from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..db import get_db
from .. import models, schemas
from ..services.auth import get_current_user

router = APIRouter()

@router.post("/templates", response_model=schemas.QuestionnaireTemplateRead)
def create_template(payload: schemas.QuestionnaireTemplateCreate, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    existing = db.query(models.QuestionnaireTemplate).filter(models.QuestionnaireTemplate.name == payload.name).first()
    if existing:
        raise HTTPException(status_code=400, detail="Template exists")
    t = models.QuestionnaireTemplate(name=payload.name)
    db.add(t)
    db.flush()
    for q in payload.questions:
        db.add(models.QuestionnaireQuestion(template_id=t.id, text=q.text, type=q.type, options=q.options))
    db.commit()
    db.refresh(t)
    return t

@router.get("/templates", response_model=list[schemas.QuestionnaireTemplateRead])
def list_templates(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.QuestionnaireTemplate).all()

@router.post("/applications/{application_id}/responses")
def submit_responses(application_id: int, template_id: int, answers: dict[str, str], db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    app = db.query(models.Application).get(application_id)
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    t = db.query(models.QuestionnaireTemplate).get(template_id)
    if not t:
        raise HTTPException(status_code=404, detail="Template not found")
    r = models.QuestionnaireResponse(application_id=application_id, template_id=template_id, answers=answers)
    db.add(r)
    db.commit()
    return {"status": "ok"}
