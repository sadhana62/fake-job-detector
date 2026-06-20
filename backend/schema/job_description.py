from pydantic import BaseModel


class JobDescription(BaseModel):
    title : str
    company: str
    salary: str
    description: str