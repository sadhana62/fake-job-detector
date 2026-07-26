try:
    from ..engine.text_parser import extract_all
    from ..engine.rule_engine import score_suspicion
    from ..schemas.schema import JobDescription
except ImportError:  # Support running `uvicorn main:app` inside backend/
    from engine.text_parser import extract_all
    from engine.rule_engine import score_suspicion
    from schemas.schema import JobDescription
from backend.app.engine.text_parser import extract_all
from backend.app.engine.rule_engine import score_suspicion
from backend.app.schemas.schema import JobDescription
from dataclasses import asdict



def analysis_job(raw_text:JobDescription):
    description = raw_text.description
    extract_job = extract_all(description)
    score = score_suspicion(extract_job, description)

    return {
        "info" : asdict(extract_job),
        "score": asdict(score)
    }




    

    


# ─── Main ───────────────────────────────────────────────────────

def analyze_jd(text: str):
    """Analyze a job description and print a full report."""
    info = extract_all(text)
    score = score_suspicion(info, text)
    return info, score


if __name__ == "__main__":

    SAMPLE_LEGIT = """
    Job Title: Senior Python Developer
    Company: Infosys Ltd
    Website: https://www.infosys.com
    LinkedIn: https://www.linkedin.com/company/infosys
    Location: Bangalore, India
    Experience: 5-8 years
    Salary: 18-25 LPA

    We are looking for a Senior Python Developer to join our cloud
    engineering team. You will work with AWS, Docker, Kubernetes,
    and modern CI/CD pipelines.

    Required Skills:
    - Python, Django, Flask
    - AWS (EC2, S3, Lambda)
    - Docker, Kubernetes
    - SQL, PostgreSQL
    - Git, CI/CD
    - Strong communication and problem solving skills

    Contact: careers@infosys.com
    """

    SAMPLE_FAKE = """
    CONGRATULATIONS!!! YOU HAVE BEEN SELECTED!!!

    URGENT HIRING — Work from home and earn $5000 per day!!!
    No experience needed! No interview required!

    Just pay a small registration fee of $50 and START EARNING
    IMMEDIATELY!! Guaranteed income!! Unlimited earning potential!!

    This is a data entry job. Easy copy paste work.

    Send your bank details to: hiring.manager2024@gmail.com
    WhatsApp us to apply: +91-9876543210
    """







