from fastapi import FastAPI
from backend.schemas.schema import JobAnalysisResoponse,JobDescription
from fastapi.middleware.cors import CORSMiddleware
from backend.services.job_service import analysis_job


app = FastAPI()


origins = [
    "http://127.0.0.1:8000",  # fastapi
    "http://localhost:5173",  # Vite
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/detect",response_model=JobAnalysisResoponse)
def job_analysis(raw_text:JobDescription):
    return analysis_job(raw_text=raw_text)