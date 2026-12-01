# Resume–Job Description Matcher

A Streamlit application that extracts information from a PDF resume and compares the candidate profile with a pasted job description. The assessment reports an overall suitability score, strengths, areas for improvement, matched skills, and key skills that may be missing.

## How it works

1. Upload a text-based PDF resume.
2. The app extracts its text and parses structured resume information.
3. Paste the job description.
4. Run the suitability assessment and review the score and skill analysis.

The app is built with Streamlit. PDF extraction and resume parsing are handled by modules in `core/`, and the matching assessment is provided by `core.profiler.match_profile_to_job`.

## Requirements

- Python 3.9 or later
- A Groq API key for the Groq-backed assessment

## Installation

Clone the repository and enter its directory:

```bash
git clone https://github.com/sherylshiya/Job_description_compatibility.git
cd Job_description_compatibility
```

Create and activate a virtual environment (recommended), then install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Configuration

Set the Groq API key in an environment file or your shell. For an environment file, create `.env` in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Keep `.env` private and do not commit API keys. The Groq integration is in `core/groq_llm.py`.

## Run the app

From the project root, start Streamlit:

```bash
streamlit run app.py
```

Streamlit will print a local URL to open in your browser. Upload a PDF resume, paste the job description, and select **Assess Suitability**.

## Results

The assessment can include:

- Overall suitability score from 1 to 100
- Summary of the match
- Strengths and areas for improvement
- Relevant skills found in both the resume and job description
- Key job skills not explicitly found in the resume

Treat the score as a guidance aid. It is based on extracted text and model output, and should not be treated as a hiring decision or a definitive measure of qualifications.

## Limitations

- The app accepts PDF resumes only.
- Image-only or scanned PDFs may not yield extractable text; OCR is not described as part of the current flow.
- Parsing and matching quality depends on resume formatting, extracted text, and the assessment model.

## Project structure

```text
.
├── app.py
├── core/
│   ├── groq_llm.py
│   ├── pdfloader.py
│   ├── profiler.py
│   ├── resumeparser.py
│   └── vectorstore.py
└── requirements.txt
```

## License

Add a license file to the repository if you want to specify how others may use, modify, or distribute this project.
