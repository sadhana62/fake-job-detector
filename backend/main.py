from fastapi import FastAPI
from backend.schemas.schema import JobAnalysisResoponse,JobDescription
from fastapi.middleware.cors import CORSMiddleware
from backend.services.job_service import analysis_job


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
