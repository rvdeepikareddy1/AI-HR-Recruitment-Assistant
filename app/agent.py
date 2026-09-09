from langchain.agents import create_agent
from langchain_ollama import ChatOllama

from .tools import tools
from .models import Candidate


llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)


system_prompt = """
You are an AI HR Recruitment Assistant.

Use the available tools whenever they are relevant.

For experience questions, use the experience calculator.

For eligibility questions, use the eligibility checker.

For job matching, use the job skill matcher.

For interview questions, use the interview question generator.

For HR policy questions, use the company policy search tool.

Give clear and concise answers.
"""


agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt
)


structured_llm = llm.with_structured_output(
    Candidate
)


def run_agent(user_input: str) -> str:

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_input
                }
            ]
        }
    )

    return response["messages"][-1].content


def parse_resume(resume_text: str) -> Candidate:
    """
    Extract structured candidate information
    from a resume.
    """

    prompt = f"""
Extract the following information from this resume.

Return:
- candidate name
- actual work experience in years
- technical skills
- education
- certifications

Rules:

1. Work experience means actual employment or internships.
2. Education duration is NOT work experience.
3. If there is no employment or internship, experience = 0.
4. Only extract skills explicitly mentioned in the resume.
5. Do not treat education or certification names as skills.
6. Do not invent information.
7. Remove duplicate skills.

Resume:

{resume_text}
"""

    candidate = structured_llm.invoke(prompt)

    # ---------------------------------------------------------
    # Safety check for experience
    # ---------------------------------------------------------

    resume_lower = resume_text.lower()

    experience_keywords = [
        "work experience",
        "professional experience",
        "employment",
        "work history",
        "internship",
        "internships"
    ]

    has_experience_section = any(
        keyword in resume_lower
        for keyword in experience_keywords
    )

    if not has_experience_section:
        candidate.experience = 0

    # ---------------------------------------------------------
    # Clean skills
    # ---------------------------------------------------------

    cleaned_skills = []

    for skill in candidate.skills:

        skill = skill.strip()

        if not skill:
            continue

        if skill.lower() in {
            "ibm career education program",
            "building agents with agentic ai"
        }:
            continue

        if skill not in cleaned_skills:
            cleaned_skills.append(skill)

    candidate.skills = cleaned_skills

    # ---------------------------------------------------------
    # Remove duplicate education
    # ---------------------------------------------------------

    candidate.education = list(
        dict.fromkeys(
            item.strip()
            for item in candidate.education
            if item.strip()
        )
    )

    # ---------------------------------------------------------
    # Remove duplicate certifications
    # ---------------------------------------------------------

    candidate.certifications = list(
        dict.fromkeys(
            item.strip()
            for item in candidate.certifications
            if item.strip()
        )
    )

    return candidate