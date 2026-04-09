from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class UserBase(BaseModel):
    username: str
    email: str
    role: str = "recruiter"

class UserCreate(UserBase):
    password: str

class UserRead(UserBase):
    id: int
    is_active: bool
    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

class ApplicationCreate(BaseModel):
    candidate_id: int
    job_id: int

class ApplicationRead(BaseModel):
    id: int
    candidate_id: int
    job_id: int
    status: str
    score: float
    candidate: Optional[CandidateRead] = None
    job: Optional[JobRead] = None
    class Config:
        from_attributes = True

class CandidateCreate(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    resume_text: Optional[str] = None
    resume_url: Optional[str] = None
    skills: List[str] = Field(default_factory=list)

class CandidateRead(BaseModel):
    id: int
    name: str
    email: str
    phone: Optional[str] = None
    resume_url: Optional[str] = None
    skills: List[str] = Field(default_factory=list)
    class Config:
        from_attributes = True

class JobCreate(BaseModel):
    title: str
    description: Optional[str] = None
    skills: List[str] = Field(default_factory=list)

class JobRead(BaseModel):
    id: int
    title: str
    skills: List[str] = Field(default_factory=list)
    class Config:
        from_attributes = True

class BulkCandidates(BaseModel):
    items: List[CandidateCreate]

class ScorecardItemTemplateCreate(BaseModel):
    label: str
    weight: float = 1.0
    scale_max: int = 5

class ScorecardTemplateCreate(BaseModel):
    name: str
    items: List[ScorecardItemTemplateCreate]

class ScorecardTemplateRead(BaseModel):
    id: int
    name: str
    items: List[Dict[str, Any]]
    class Config:
        from_attributes = True

class QuestionnaireQuestionCreate(BaseModel):
    text: str
    type: str = "text"
    options: List[str] = Field(default_factory=list)

class QuestionnaireTemplateCreate(BaseModel):
    name: str
    questions: List[QuestionnaireQuestionCreate]

class QuestionnaireTemplateRead(BaseModel):
    id: int
    name: str
    questions: List[Dict[str, Any]]
    class Config:
        from_attributes = True

class ReportRequest(BaseModel):
    detail_level: str = "summary"
