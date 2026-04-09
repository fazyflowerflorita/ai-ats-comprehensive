from fastapi import FastAPI, Request
from .config import settings
from .db import Base, engine
from .routers import candidates, jobs, uploads, exports, scorecards, questionnaires, reports, auth, applications, analytics

app = FastAPI(title="AI ATS", version="0.1.0")

Base.metadata.create_all(bind=engine)

@app.middleware("http")
async def add_compliance_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Data-Residency"] = settings.data_residency
    return response

app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(candidates.router, prefix="/candidates", tags=["candidates"])
app.include_router(jobs.router, prefix="/jobs", tags=["jobs"])
app.include_router(applications.router, prefix="/applications", tags=["applications"])
app.include_router(uploads.router, prefix="/uploads", tags=["uploads"])
app.include_router(exports.router, prefix="/exports", tags=["exports"])
app.include_router(scorecards.router, prefix="/scorecards", tags=["scorecards"])
app.include_router(questionnaires.router, prefix="/questionnaires", tags=["questionnaires"])
app.include_router(reports.router, prefix="/reports", tags=["reports"])
app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])

@app.get("/health")
def health():
    return {"status": "ok", "bulk_upload_limit": settings.bulk_upload_max_items, "data_residency": settings.data_residency}
