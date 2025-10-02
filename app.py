import streamlit as st
import tempfile
import os
from core.pdfloader import extract_text_from_pdf
from core.resumeparser import parse_resume_data
from core.profiler import match_profile_to_job # NEW IMPORT for profiler logic
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Resume Matcher")

st.title("🎯 Resume-Job Description Matcher")
st.markdown("Upload a PDF resume and paste a job description to assess suitability.")

# --- Resume Upload and Parsing ---
st.subheader("1. Upload Resume")
uploaded_file = st.file_uploader("Upload a PDF Resume", type="pdf")

parsed_resume_data = {} # Initialize to store parsed data

if uploaded_file:
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        tmp_file.write(uploaded_file.read())
        pdf_path = tmp_file.name

    st.success("Resume uploaded successfully! Processing...")

    try:
        resume_text = extract_text_from_pdf(pdf_path)

        if not resume_text.strip():
            st.warning("Could not extract any text from the PDF. Please ensure it's not an image-only PDF.")
        else:
            with st.spinner("Extracting information from resume..."):
                parsed_resume_data = parse_resume_data(resume_text)

            st.subheader("Extracted Resume Information:")
            if parsed_resume_data:
   
                st.success("Resume parsed successfully!")
            else:
                 st.warning("No structured information could be extracted from the resume.")

    except Exception as e:
        st.error(f"An error occurred during resume processing: {e}")
        st.info("Please try uploading a different PDF or check the console for more details.")

    finally:
        if os.path.exists(pdf_path):
            os.remove(pdf_path)

# --- Job Description Input and Matching ---
st.subheader("2. Enter Job Description")
job_description = st.text_area(
    "Paste the Job Description (JD) here:",
    height=300,
    placeholder="e.g., 'We are looking for a highly motivated Software Engineer...' Copy-paste the full JD text here."
)

# Only show the "Assess Suitability" button if both resume data is parsed AND job description is present
if parsed_resume_data and job_description:
    st.subheader("3. Suitability Assessment")
    # NEW: Add a button to trigger the assessment
    if st.button("Assess Suitability"):
        with st.spinner("Analyzing match..."):
            suitability_assessment = match_profile_to_job(parsed_resume_data, job_description)

        if suitability_assessment:
            st.success("Assessment Complete!")
            
            score = suitability_assessment.get("suitability_score_1_to_100", "N/A")
            overall_assessment = suitability_assessment.get("overall_assessment", "N/A")
            strengths = suitability_assessment.get("strengths", [])
            areas_for_improvement = suitability_assessment.get("areas_for_improvement", [])
            relevant_skills_match = suitability_assessment.get("relevant_skills_match", [])
            missing_key_skills = suitability_assessment.get("missing_key_skills", [])

            st.markdown(f"### Overall Suitability: **{score}%**")
            st.markdown(f"**Assessment Summary:** {overall_assessment}")

            st.markdown("---")
            st.markdown("#### Strengths:")
            if strengths:
                for s in strengths:
                    st.write(f"- {s}")
            else:
                st.write("No specific strengths highlighted.")

            st.markdown("#### Areas for Improvement:")
            if areas_for_improvement:
                for a in areas_for_improvement:
                    st.write(f"- {a}")
            else:
                st.write("No specific areas for improvement highlighted.")

            st.markdown("---")
            st.markdown("#### Relevant Skills Matched:")
            if relevant_skills_match:
                st.write(", ".join(relevant_skills_match))
            else:
                st.write("No direct skill matches found.")
            
            st.markdown("#### Missing Key Skills from JD:")
            if missing_key_skills:
                st.write(", ".join(missing_key_skills))
            else:
                st.write("No key skills from the JD are explicitly missing from the resume.")

            # Optional: Show raw assessment JSON for debugging
            # st.markdown("#### Raw Assessment Data (for debugging):")
            # st.json(suitability_assessment)

        else:
            st.warning("Could not generate a suitability assessment. Please try again.")
elif uploaded_file and not job_description:
    st.info("Please paste a job description to proceed with the matching.")

