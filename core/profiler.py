import os
import json
import re # Make sure this import is present at the top
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def match_profile_to_job(resume_data: dict, job_description: str) -> dict:
    """
    Compares parsed resume data against a job description using an LLM
    and provides a suitability assessment in a structured format.

    Args:
        resume_data (dict): The structured resume data (output from resumeparser.py).
        job_description (str): The full text content of the job description.

    Returns:
        dict: A dictionary containing the matching assessment (score, strengths, etc.),
              or an empty dictionary if matching fails.
    """
    if not resume_data or not job_description.strip():
        print("Warning: Missing resume data or job description for matching.")
        return {}

    llm = ChatOpenAI(
        model_name=os.getenv("OPENAI_MODEL_NAME"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_api_base=os.getenv("OPENAI_API_BASE"),
        temperature=0.1
    )

    # Define the desired JSON schema for the suitability assessment.
    response_schema = {
        "type": "object",
        "properties": {
            "suitability_score_1_to_100": {
                "type": "integer",
                "minimum": 0,
                "maximum": 100,
                "description": "Overall suitability score for the job, from 1 to 100."
            },
            "strengths": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Key strengths of the resume that align well with the job description."
            },
            "areas_for_improvement": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Skills, experiences, or qualifications mentioned in the job description that are missing or weak in the resume."
            },
            "relevant_skills_match": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Specific skills from the resume that directly match skills mentioned in the job description."
            },
            "missing_key_skills": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Key skills mentioned in the job description that are not clearly present in the resume."
            },
            "overall_assessment": {
                "type": "string",
                "description": "A brief, concise summary of the candidate's overall fit for the role."
            }
        },
        "required": ["suitability_score_1_to_100", "strengths", "areas_for_improvement", "overall_assessment"]
    }

    prompt_template = f"""
    You are an expert recruitment analyst. Your task is to compare a candidate's resume profile
    with a given job description and provide a suitability assessment.

    Analyze the candidate's skills, experience, education, and other relevant information from the resume
    against the requirements and preferences detailed in the job description.

    Provide your assessment as a JSON object, strictly following this schema:
    {json.dumps(response_schema, indent=2)}

    If a field's information is not applicable or cannot be determined, use an empty array for lists, 0 for score, or "N/A" for strings, but try to provide all required fields.

    ---
    Candidate Resume Profile (JSON format):
    {json.dumps(resume_data, indent=2)}

    ---
    Job Description:
    {job_description}
    ---

    Please provide the structured suitability assessment.
    """

    try:
        response = llm.invoke(prompt_template)
        json_string = response.content

        # This is the critical part to re-verify
        # Use regex to find the JSON content enclosed in triple backticks (```json ... ``` or ``` ... ```)
        # re.DOTALL makes sure '.' matches newlines as well
        match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", json_string, re.DOTALL)
        
        json_content_to_parse = "" # Initialize
        if match:
            # If a JSON code block is found, use its content
            json_content_to_parse = match.group(1)
            print(f"Extracted JSON block:\n{json_content_to_parse}") # For debugging
        else:
            # Fallback: if no code block is found, try to parse the entire response.
            # This is less robust but might work if the LLM sometimes doesn't use backticks.
            json_content_to_parse = json_string
            print("No JSON code block found. Attempting to parse raw response.") # For debugging
            print(f"Raw response:\n{json_content_to_parse}") # For debugging

        parsed_assessment = json.loads(json_content_to_parse) # Use the extracted content here
        return parsed_assessment

    except json.JSONDecodeError as e:
        print(f"Error decoding JSON from LLM response for matching: {e}")
        print(f"LLM Response (raw): {json_string}")
        print(f"Attempted to parse (after regex): {json_content_to_parse}") # Shows what was fed to json.loads
        return {}
    except Exception as e:
        print(f"An unexpected error occurred during LLM call for matching: {e}")
        return {}
