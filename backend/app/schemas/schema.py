from pydantic import BaseModel
from typing import List,Optional

class JobDescription(BaseModel):
    description: str


class SuspicionScoreResponse(BaseModel):
    total : int
    reasons : List 
    verdict : str


class ExtractedInfoResponse(BaseModel):
    company_name: Optional[str] = None
    company_website: Optional[str] = None
    linkedin_url: Optional[str] = None
    job_title: Optional[str] = None
    location: Optional[str] = None
    salary: Optional[str] = None
    experience: Optional[str] = None
    skills: list
    contact_email: Optional[str] = None
    red_flags: list

class JobAnalysisResoponse(BaseModel):
    info : ExtractedInfoResponse
    score : SuspicionScoreResponse