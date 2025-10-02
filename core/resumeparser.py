import os
import json
import re 
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv

load_dotenv()

def parse_resume_data(resume_text: str) -> dict:
    """
    Parses the given resume text to extract structured information
    using an LLM with a defined JSON schema.

    Args:
        resume_text (str): The full text content of the resume.

    Returns:
        dict: A dictionary containing the extracted resume data,
              or an empty dictionary if extraction fails.
    """
    if not resume_text.strip():
        print("Warning: Empty resume text provided for parsing.")
        return {}

    llm = ChatOpenAI(
        model_name=os.getenv("OPENAI_MODEL_NAME"),
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        openai_api_base=os.getenv("OPENAI_API_BASE"),
        temperature=0.1
    )

    response_schema = {
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "Full name of the candidate"},
            "email": {"type": "string", "description": "Candidate's email address"},
            "phone_number": {"type": "string", "description": "Candidate's phone number"},
            "location": {"type": "string", "description": "Candidate's city, state, or country"},
            "skills": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of key technical and soft skills"
            },
            "experience": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string"},
                        "company": {"type": "string"},
                        "start_date": {"type": "string"},
                        "end_date": {"type": "string", "description": "Use 'Present' if ongoing"},
                        "description": {"type": "string", "description": "Key responsibilities and achievements"}
                    },
                    "required": ["title", "company", "start_date"]
                },
                "description": "List of work experiences"
            },
            "education": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "degree": {"type": "string"},
                        "institution": {"type": "string"},
                        "graduation_date": {"type": "string"}
                    },
                    "required": ["degree", "institution"]
                },
                "description": "List of educational qualifications"
            },
            "certifications": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of professional certifications"
            },
            "linkedin_profile": {"type": "string", "description": "URL of the candidate's LinkedIn profile"},
            "github_profile": {"type": "string", "description": "URL of the candidate's GitHub profile"}
        },
        "required": ["name", "email"]
    }

    prompt_template = f"""
    You are an expert resume parser. Extract the following information from the provided resume text.
    Return the extracted data as a JSON object strictly following this schema:
    {json.dumps(response_schema, indent=2)}

    If a field is not found, omit it from the JSON output unless it's marked as "required" in the schema,
    in which case use "N/A" or an empty string/array as appropriate.
    For dates, try to extract them as clearly as possible (e.g., "Jan 2020", "2023").
    For skills, provide a list of individual skills.
    For experience and education, break down into individual entries.

    Resume Text:
    ---
    {resume_text}
    ---
    """

    try:
        response = llm.invoke(prompt_template)
        json_string = response.content

        # --- START OF NEW/MODIFIED CODE ---
        # Use regex to find the JSON content enclosed in triple backticks (```json ... ``` or ``` ... ```)
        match = re.search(r"```(?:json)?\s*(\{.*\})\s*```", json_string, re.DOTALL)
        if match:
            # If a JSON code block is found, use its content
            json_content_to_parse = match.group(1)
        else:
            # Fallback: if no code block is found, try to parse the entire response.
            # This is less robust but might work if the LLM sometimes doesn't use backticks.
            json_content_to_parse = json_string
        # --- END OF NEW/MODIFIED CODE ---

        parsed_data = json.loads(json_content_to_parse) # Use the extracted content here
        return parsed_data

    except json.JSONDecodeError as e:
        print(f"Error decoding JSON from LLM response: {e}")
        print(f"LLM Response (raw): {json_string}") # Print raw string for debugging
        print(f"Attempted to parse: {json_content_to_parse}") # Print what was actually passed to json.loads
        return {}
    except Exception as e:
        print(f"An error occurred during LLM call: {e}")
        return {}

