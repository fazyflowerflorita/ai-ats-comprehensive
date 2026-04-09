from sqlalchemy import Column, Integer, String, Text, ForeignKey, Float, JSON, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default="recruiter") # admin, recruiter, hiring_manager
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Candidate(Base):
    __tablename__ = "candidates"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    phone = Column(String, index=True)
    resume_text = Column(Text)
    resume_url = Column(String, nullable=True)
    skills = Column(JSON, default=[])
    created_at = Column(DateTime, default=datetime.utcnow)

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(Text)
    skills = Column(JSON, default=[])
    created_at = Column(DateTime, default=datetime.utcnow)

class Application(Base):
    __tablename__ = "applications"
    id = Column(Integer, primary_key=True, index=True)
    candidate_id = Column(Integer, ForeignKey("candidates.id"))
    job_id = Column(Integer, ForeignKey("jobs.id"))
    recruiter_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(String, default="applied")
    score = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)
    candidate = relationship("Candidate")
    job = relationship("Job")
    recruiter = relationship("User")

class ScorecardTemplate(Base):
    __tablename__ = "scorecard_templates"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    items = relationship("ScorecardItemTemplate", cascade="all, delete-orphan")

class ScorecardItemTemplate(Base):
    __tablename__ = "scorecard_item_templates"
    id = Column(Integer, primary_key=True)
    template_id = Column(Integer, ForeignKey("scorecard_templates.id"))
    label = Column(String)
    weight = Column(Float, default=1.0)
    scale_max = Column(Integer, default=5)

class Scorecard(Base):
    __tablename__ = "scorecards"
    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("applications.id"))
    template_id = Column(Integer, ForeignKey("scorecard_templates.id"))
    total = Column(Float, default=0.0)
    finalized = Column(Boolean, default=False)
    items = relationship("ScorecardItem", cascade="all, delete-orphan")

class ScorecardItem(Base):
    __tablename__ = "scorecard_items"
    id = Column(Integer, primary_key=True)
    scorecard_id = Column(Integer, ForeignKey("scorecards.id"))
    label = Column(String)
    weight = Column(Float, default=1.0)
    scale_max = Column(Integer, default=5)
    value = Column(Float, default=0.0)

class QuestionnaireTemplate(Base):
    __tablename__ = "questionnaire_templates"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True)
    questions = relationship("QuestionnaireQuestion", cascade="all, delete-orphan")

class QuestionnaireQuestion(Base):
    __tablename__ = "questionnaire_questions"
    id = Column(Integer, primary_key=True)
    template_id = Column(Integer, ForeignKey("questionnaire_templates.id"))
    text = Column(String)
    type = Column(String, default="text")
    options = Column(JSON, default=[])

class QuestionnaireResponse(Base):
    __tablename__ = "questionnaire_responses"
    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("applications.id"))
    template_id = Column(Integer, ForeignKey("questionnaire_templates.id"))
    answers = Column(JSON, default={})
