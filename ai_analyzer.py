import os
import json
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def get_ai_response(prompt):

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": "You are SkillSync AI, an expert career assistant. Return valid JSON only."
            },
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2
    )

    result = response.choices[0].message.content

    start = result.find("{")
    end = result.rfind("}") + 1

    if start == -1 or end == 0:
        raise ValueError("Invalid AI response")

    return json.loads(result[start:end])


# ==========================================
# JOB MATCHING ANALYSIS
# ==========================================

def analyze_resume(resume, job_description):

    prompt = f"""
    Analyze the candidate resume against the job description.

    RESUME:
    {resume}

    JOB DESCRIPTION:
    {job_description}

    Return ONLY JSON:

    {{
        "candidate_summary": "Candidate summary",
        "match_score": 80,
        "matching_skills": ["Python", "SQL"],
        "missing_skills": ["Docker", "AWS"],

        "ats_score": 75,

        "ats_feedback": [
            "Add relevant keywords",
            "Improve project descriptions"
        ],

        "recommended_roles": [
            "Python Developer",
            "Data Analyst"
        ],

        "recommended_jobs": [
            {{
                "job_title": "Python Developer",
                "company": "Not specified",
                "required_skills": ["Python", "SQL"],
                "match_percentage": 85,
                "reason": "Good Python knowledge"
            }},
            {{
                "job_title": "Data Analyst",
                "company": "Not specified",
                "required_skills": ["Python", "Excel", "SQL"],
                "match_percentage": 75,
                "reason": "Good analytical skills"
            }}
        ],

        "learning_recommendations": [
            "Learn Docker",
            "Improve SQL"
        ],

        "resume_improvements": [
            "Add measurable achievements",
            "Improve professional summary"
        ]
    }}

    Instructions:
    - Scores must be between 0 and 100.
    - Identify skills based on the actual resume.
    - Recommend 3 to 5 job profiles.
    - Do not invent actual job vacancies.
    - Return valid JSON only.
    """

    data = get_ai_response(prompt)

    data["match_score"] = max(
        0, min(100, int(data["match_score"]))
    )

    data["ats_score"] = max(
        0, min(100, int(data["ats_score"]))
    )

    return data


# ==========================================
# INDEPENDENT ATS RESUME CHECKER
# ==========================================

def check_ats_score(resume):

    prompt = f"""
    You are a professional ATS resume evaluation system.

    Analyze the following resume independently.
    Do not require a job description.

    RESUME:
    {resume}

    Evaluate:

    1. Resume structure
    2. Contact information
    3. Professional summary
    4. Technical skills
    5. Education section
    6. Work experience or internships
    7. Projects
    8. Relevant keywords
    9. Readability
    10. Overall completeness

    Return ONLY valid JSON in this format:

    {{
        "ats_score": 78,

        "score_breakdown": {{
            "Contact Information": 90,
            "Professional Summary": 80,
            "Skills": 85,
            "Education": 90,
            "Experience": 65,
            "Projects": 75,
            "Keywords": 70,
            "Readability": 80
        }},

        "strengths": [
            "Good technical skills section",
            "Relevant projects included"
        ],

        "weaknesses": [
            "Professional summary needs improvement",
            "Experience section lacks details"
        ],

        "missing_sections": [
            "Certifications"
        ],

        "keyword_suggestions": [
            "Python",
            "SQL",
            "Machine Learning"
        ],

        "improvement_suggestions": [
            "Add measurable project achievements",
            "Include relevant certifications",
            "Use clear section headings"
        ],

        "overall_feedback": "Detailed resume evaluation"
    }}

    IMPORTANT:
    - Score must be between 0 and 100.
    - Give credit only for information actually present.
    - Do not assume missing information.
    - Do not claim guaranteed ATS compatibility.
    - Return valid JSON only.
    """

    data = get_ai_response(prompt)

    data["ats_score"] = max(
        0, min(100, int(data["ats_score"]))
    )

    return data
