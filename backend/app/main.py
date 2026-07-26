from fastapi import FastAPI
from fastapi import HTTPException
from fastapi.middleware.cors import CORSMiddleware

try:
    from .schemas.schema import (
        JobAnalysisResoponse,
        JobDescription,
        CompanyLookupRequest,
        CompanyResearchResponse,
    )
    from .services.job_service import analysis_job
    from .services.company_service import CompanyResearchError, research_company
except ImportError:  # Support running `uvicorn main:app` inside backend/
    from schemas.schema import (
        JobAnalysisResoponse,
        JobDescription,
        CompanyLookupRequest,
        CompanyResearchResponse,
    )
    from services.job_service import analysis_job
    from services.company_service import CompanyResearchError, research_company
from backend.app.schemas.schema import JobAnalysisResoponse,JobDescription
from fastapi.middleware.cors import CORSMiddleware
from backend.app.services.job_service import analysis_job


app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/detect",response_model=JobAnalysisResoponse)
def job_analysis(raw_text:JobDescription):
    return analysis_job(raw_text=raw_text)


@app.post("/api/company-research", response_model=CompanyResearchResponse)
def company_research(payload: CompanyLookupRequest):
    try:
        return research_company(payload.url)
    except CompanyResearchError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
