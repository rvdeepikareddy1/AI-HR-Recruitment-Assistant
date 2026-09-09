from datetime import datetime

from langchain_core.tools import tool
from langchain_ollama import ChatOllama

from .rag import search_hr_documents


llm = ChatOllama(
    model="qwen2.5:3b",
    temperature=0
)


@tool
def experience_calculator(start_year: int) -> int:
    """Calculate years of experience from the candidate's starting year."""

    current_year = datetime.now().year
    return current_year - start_year


@tool
def eligibility_checker(skills: str) -> str:
    """Check whether a candidate has all required skills: Python, SQL, and Git."""

    required_skills = {"python", "sql", "git"}

    candidate_skills = {
        skill.strip().lower()
        for skill in skills.split(",")
        if skill.strip()
    }

    missing_skills = required_skills - candidate_skills

    if not missing_skills:
        return "Eligible"

    return (
        f"Not Eligible. Missing skills: "
        f"{', '.join(sorted(missing_skills))}"
    )


@tool
def interview_questions(
    candidate_skills: str,
    required_skills: str
) -> str:
    """Generate interview questions based on the job requirements and candidate skills."""

    def normalize_skill(skill: str) -> str:
        skill = skill.strip().lower()

        aliases = {
            "dsa": "data structures and algorithms",
            "data structures & algorithms":
                "data structures and algorithms",
            "data structures and algorithm":
                "data structures and algorithms",
            "rest api": "rest apis",
            "restful api": "rest apis",
            "restful apis": "rest apis"
        }

        return aliases.get(skill, skill)

    candidate_set = {
        normalize_skill(skill)
        for skill in candidate_skills.split(",")
        if skill.strip()
    }

    required_list = [
        normalize_skill(skill)
        for skill in required_skills.split(",")
        if skill.strip()
    ]

    if not required_list:
        return "No job skills were provided."

    matched_skills = [
        skill
        for skill in required_list
        if skill in candidate_set
    ]

    missing_skills = [
        skill
        for skill in required_list
        if skill not in candidate_set
    ]

    questions = []

    # Questions for skills the candidate has
    for skill in matched_skills[:5]:
        questions.append(
            f"Explain your experience with {skill} "
            f"and describe a project where you used it."
        )

    # Questions for missing skills
    for skill in missing_skills[:2]:
        questions.append(
            f"What do you know about {skill}, "
            f"and how would you approach learning or using it?"
        )

    if not questions:
        return "No interview questions could be generated."

    return "\n".join(
        f"{index + 1}. {question}"
        for index, question in enumerate(questions)
    )


@tool
def company_policy_search(question: str) -> str:
    """Search HR documents and answer questions using only retrieved information."""

    documents = search_hr_documents(question, k=3)

    if not documents:
        return "No relevant information was found in the HR documents."

    context = "\n\n".join(
        document.page_content
        for document in documents
    )

    prompt = f"""
You are an HR policy assistant.

Answer the user's question using ONLY the information provided
in the context below.

If the context does not contain enough information to answer,
say that the information is not available in the HR documents.

Do not make up policies.

Question:
{question}

Context:
{context}

Answer clearly and concisely.
"""

    response = llm.invoke(prompt)

    return response.content


@tool
def job_skill_matcher(
    candidate_skills: str,
    required_skills: str,
    candidate_experience: int = 0,
    minimum_experience: int = 0
) -> dict:
    """Compare candidate skills and experience with job requirements."""

    def normalize_skill(skill: str) -> str:
        skill = skill.strip().lower()

        aliases = {
            "dsa": "data structures and algorithms",
            "data structures & algorithms":
                "data structures and algorithms",
            "data structures and algorithm":
                "data structures and algorithms",
            "rest api": "rest apis",
            "restful api": "rest apis",
            "restful apis": "rest apis",
            "git hub": "github",
        }

        return aliases.get(skill, skill)

    candidate_set = {
        normalize_skill(skill)
        for skill in candidate_skills.split(",")
        if skill.strip()
    }

    required_set = {
        normalize_skill(skill)
        for skill in required_skills.split(",")
        if skill.strip()
    }

    if not required_set:
        return {
            "matched_skills": [],
            "missing_skills": [],
            "match_percentage": 0.0,
            "eligible": False,
            "candidate_experience": candidate_experience,
            "minimum_experience": minimum_experience
        }

    matched = candidate_set.intersection(required_set)
    missing = required_set - candidate_set

    match_percentage = (
        len(matched) / len(required_set)
    ) * 100

    experience_requirement_met = (
        candidate_experience >= minimum_experience
    )

    skills_requirement_met = not missing

    overall_eligible = (
        skills_requirement_met
        and experience_requirement_met
    )

    return {
        "matched_skills": sorted(matched),
        "missing_skills": sorted(missing),
        "match_percentage": round(match_percentage, 1),
        "eligible": overall_eligible,
        "candidate_experience": candidate_experience,
        "minimum_experience": minimum_experience
    }


tools = [
    experience_calculator,
    eligibility_checker,
    interview_questions,
    company_policy_search,
    job_skill_matcher,
]