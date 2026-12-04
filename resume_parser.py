
import os
import json
import time
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq
from pydantic import BaseModel, Field
from pypdf import PdfReader
from docx import Document



# 1. SETUP

load_dotenv()
my_api_key = os.getenv("GROQ_API_KEY")
if not my_api_key:
    raise ValueError("API key kaha hai bhai")

client = Groq(api_key=my_api_key)
model = "openai/gpt-oss-120b"

# 2. JOB DESCRIPTION
job_description = """
Description

Do you want to solve real customer problems through innovative technology?
Do you enjoy working on scalable services in a collaborative team environment?
Do you want to see your code directly impact millions of customers worldwide?

At Amazon, we hire the best minds in technology to innovate and build on behalf
of our customers. Customer obsession is part of our company DNA.

Our Software Development Engineers (SDEs) use modern technology to solve
complex problems while seeing their work's impact first-hand.

At Amazon, we believe in ownership at every level. As an SDE-I, you'll own
the entire lifecycle of your code - from design through deployment and
ongoing operations.

Key job responsibilities

- Collaborate and communicate effectively with experienced teams.
- Design and develop scalable solutions using cloud-native architectures.
- Participate in code reviews and technical documentation.
- Build resilient distributed systems.
- Use GenAI and AI-powered tools to enhance development productivity.
- Write clean and maintainable code.
- Work in an agile environment using CI/CD principles.
- Monitor, troubleshoot and resolve production issues.

Basic Qualifications

- Experience with at least one programming language such as Java, Python,
  C++, C#, Go, Rust, or TypeScript.
- Knowledge of data structures, algorithms and OOP.
- Currently has or is pursuing a bachelor's degree in Computer Science,
  Computer Engineering, Data Science, Information Systems or related STEM fields.
- Must be 18 years of age or older.

Preferred Qualifications

- Previous technical internship or project experience.
- Experience with AI development tools.
- Cloud platforms, preferably AWS.
- SQL and NoSQL databases.
- Open-source contributions.
- Version control systems.
- Debugging and troubleshooting.
- Ability to learn new technologies quickly.
- Basic understanding of SDLC.
- Problem-solving and analytical skills.
- Strong written and verbal communication.
"""



# 3. PYDANTIC MODELS

class JobD(BaseModel):
    role: str
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    minimum_experience: float | None = None
    education_requirements: list[str] = Field(default_factory=list)
    responsibilities: list[str] = Field(default_factory=list)


class Experience(BaseModel):
    company: str | None = None
    role: str | None = None
    duration: str | None = None
    description: str | None = None
    skills_used: list[str] = Field(default_factory=list)


class Resume(BaseModel):
    name: str | None = None
    email: str | None = None
    phone: str | None = None

    total_experience_years: float | None = None

    skills: list[str] = Field(default_factory=list)
    experiences: list[Experience] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)
    projects: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)


class MatchDetails(BaseModel):
    candidate_name: str
    matching_skills: list[str] = Field(default_factory=list)
    missing_important_skills: list[str] = Field(default_factory=list)
    experience_requirement_met: bool
    overall_match_percentage: float = Field(ge=0, le=100)
    final_verdict: str


class MatchResult(BaseModel):
    score: float = Field(ge=0, le=100)
    details: MatchDetails


# Generate JSON schemas from Pydantic models

jobd_schema = JobD.model_json_schema()
resume_schema = Resume.model_json_schema()
match_schema = MatchResult.model_json_schema()

# 4. EXTRACT JOB DESCRIPTION

def extract_job_description(job_description):

    system_prompt = f"""
    You are an expert HR assistant.

    Extract structured information from the job description.

    Return ONLY valid JSON matching this schema:

    {jobd_schema}

    Rules:
    - Do not return the schema itself.
    - Extract actual information.
    - Do not invent information.
    - If experience is not mentioned, return null.
    - If a list has no information, return an empty list.
    """

    user_prompt = f"""
    Analyze this job description:

    {job_description}
    """

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    response_format = {
        "type": "json_object"
    }

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )

    raw_json = response.choices[0].message.content

    data = json.loads(raw_json)

    job = JobD(**data)

    return job



# 5. READ PDF FILE

def read_pdf(file_path):

    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:

        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text



# 6. READ DOCX FILE

def read_docx(file_path):

    document = Document(file_path)

    text = ""

    # Read paragraphs
    for paragraph in document.paragraphs:

        if paragraph.text.strip():
            text += paragraph.text + "\n"

    # Read tables
    for table in document.tables:

        for row in table.rows:

            for cell in row.cells:

                if cell.text.strip():
                    text += cell.text + "\n"

    return text


# --------------------------------
# 7. READ RESUME
# --------------------------------

def read_resume(file_path):

    if file_path.suffix.lower() == ".pdf":

        return read_pdf(file_path)

    elif file_path.suffix.lower() == ".docx":

        return read_docx(file_path)

    else:

        return None

# 8. PARSE RESUME USING GROQ

def parse_resume(resume_text):
    if not resume_text or not resume_text.strip():
        raise ValueError("Resume text is empty!")
    system_prompt = f"""
    You are an expert resume parser.

    Extract information from the resume based on its meaning,
    not only exact section headings.

    For example:
    - Experience
    - Professional Experience
    - Work History
    - Employment
    - Internships

    These may all contain relevant experience.

    Return ONLY valid JSON matching this schema:

    {resume_schema}

    Rules:

    1. Do not invent information.
    2. If a value is missing, return null.
    3. If a list has no information, return an empty list.
    4. Include internships inside experiences.
    5. Extract skills mentioned across the entire resume.
    """

    user_prompt = f"""
    Parse the following resume:

    {resume_text}
    """

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    response_format = {
        "type": "json_object"
    }

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )

    raw_output = response.choices[0].message.content

    data = json.loads(raw_output)

    resume = Resume(**data)

    return resume



# 9. COMPARE JOB AND RESUME

def final_score(job, resume):

    prompt = f"""
    You are an HR recruiter.

    Compare the candidate's resume with the job description.

    JOB DESCRIPTION:

    {job.model_dump_json(indent=2)}

    CANDIDATE RESUME:

    {resume.model_dump_json(indent=2)}

    Return ONLY valid JSON matching this schema:

    {match_schema}

    Rules:

    1. Give a score between 0 and 100.
    2. Identify matching skills.
    3. Identify missing important skills.
    4. Check whether experience requirements are met.
    5. Give a short final verdict.
    6. Use candidate information from the resume.
    7. Do not invent qualifications.
    8. Evaluate against the job requirements fairly.
    """

    messages = [
        {
            "role": "user",
            "content": prompt
        }
    ]

    response_format = {
        "type": "json_object"
    }

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        response_format=response_format
    )

    raw_output = response.choices[0].message.content

    data = json.loads(raw_output)

    result = MatchResult(**data)
    result.score = result.details.overall_match_percentage

    return result



# 10. PROCESS ALL RESUMES

def process_resumes(job):

    resume_folder = Path("resumes")

    all_results = []

    # Check if folder exists
    if not resume_folder.exists():
        raise FileNotFoundError("Resumes folder not found!")
    # Get all files inside resumes folder
    resume_files = list(resume_folder.iterdir())
    if not resume_files:
        print("No files found in resumes folder!")
        return all_results
    for file_path in resume_files:

        # Skip files other than PDF and DOCX
        if file_path.suffix.lower() not in [".pdf", ".docx"]:
            continue
        print("\nProcessing:", file_path.name)
        try:

            # Read resume

            resume_text = read_resume(file_path)

            if not resume_text or not resume_text.strip():

                print("Resume is empty. Skipping...")

                continue

            # Extract candidate information

            parsed_resume = parse_resume(resume_text)

            # Wait for 5 seconds

            time.sleep(5)

            # Compare candidate with job description

            result = final_score(job, parsed_resume)

            time.sleep(5)

            print("Score:", result.score)

            # Store candidate information

            all_results.append({

                "name": parsed_resume.name or "Unknown Candidate",

                "score": result.score,

                "details": result.details.model_dump()

            })

        except Exception as e:

            print("Error processing", file_path.name)

            print("Reason:", e)

            continue

    return all_results


# 11. DISPLAY RESULTS
def display_results(all_results):

    if not all_results:

        print("\nNo candidates were successfully processed.")

        return

    # Sort highest to lowest

    all_results.sort(
        key=lambda candidate: candidate["score"],
        reverse=True
    )

    # TOP 2 candidates

    top_2 = all_results[:2]

    print("\n========== TOP 2 CANDIDATES ==========")

    for candidate in top_2:

        print(
            candidate["name"],
            "-",
            candidate["score"],
            "%"
        )

        print(candidate["details"])

    # Sort lowest to highest

    worst_2 = sorted(
    all_results,
    key=lambda candidate: candidate["score"]
)[:2]

    print("\n========== LOWEST 2 CANDIDATES ==========")

    for candidate in worst_2:

        print(
            candidate["name"],
            "-",
            candidate["score"],
            "%"
        )

        print(candidate["details"])



# 12. MAIN FUNCTION

def main():

    print("Extracting Job Description...")

    job = extract_job_description(job_description)

    print("\nJob Role:", job.role)

    print("Minimum Experience:", job.minimum_experience)

    print("Education Requirements:")

    for education in job.education_requirements:

        print("-", education)

    print("\nStarting Resume Processing...")

    all_results = process_resumes(job)

    display_results(all_results)



# 13. RUN PROGRAM

if __name__ == "__main__":

    main()
