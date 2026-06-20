from fastapi import FastAPI
from backend.schema.job_description import JobDescription
from backend.services import job_services
app = FastAPI()


@app.post("api/detect")
def job_description(job:JobDescription):
    return job_services(job)