from typing import List, Optional

from pydantic import BaseModel, Field

class JobDescription(BaseModel):
    description: str


class CompanyLookupRequest(BaseModel):
    url: str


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


class CompanyResearchResponse(BaseModel):
    requested_url: str
    final_url: Optional[str] = None
    company_name: Optional[str] = None
    page_title: Optional[str] = None
    meta_description: Optional[str] = None
    about_summary: Optional[str] = None
    careers_url: Optional[str] = None
    linkedin_url: Optional[str] = None
    contact_emails: List[str] = Field(default_factory=list)
    contact_phones: List[str] = Field(default_factory=list)
    social_links: List[str] = Field(default_factory=list)
