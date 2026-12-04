# AI Resume Parser & Job Matching System

An AI-powered Python project that extracts candidate information from PDF/DOCX resumes, analyzes job descriptions, and ranks candidates based on their job suitability.

## Features

- Extracts job requirements using AI.
- Parses PDF and DOCX resumes.
- Extracts candidate skills, experience, education, and projects.
- Compares resumes with job descriptions.
- Generates match scores and detailed evaluations.
- Ranks top and lowest matching candidates.

## Tech Stack

- Python
- Groq API (`openai/gpt-oss-120b`)
- Pydantic
- PyPDF
- python-docx
- python-dotenv

## Project Structure

```text
AI-Resume-Parser/
├── resumes/
├── resume_parser.py
├── .env
├── .gitignore
└── README.md
```

## Setup & Run

**1. Install dependencies**

```bash
uv add groq python-dotenv pydantic pypdf python-docx
```

**2. Add your Groq API key to `.env`**

```env
GROQ_API_KEY=your_api_key
```

**3. Add PDF/DOCX resumes to the `resumes/` folder.**

**4. Run the project**

```bash
python resume_parser.py
```

## Workflow

Job Description → AI Extraction → Resume Parsing → Candidate Matching → Match Scoring → Candidate Ranking

## Future Improvements

- CSV/Excel report generation
- Web-based dashboard
- MongoDB integration
- OCR support for scanned resumes

## Author

**Daman Soni**

GitHub: [daman24-hub](https://github.com/daman24-hub)
