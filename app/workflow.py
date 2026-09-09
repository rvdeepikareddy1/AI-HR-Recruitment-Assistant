from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from .agent import parse_resume
from .job_parser import (
    extract_required_skills,
    extract_minimum_experience
)
from .resume_parser import extract_text_from_pdf
from .tools import job_skill_matcher, interview_questions
from .models import ScreeningReport


class RecruitmentState(TypedDict, total=False):
    resume_path: str
    job_description_path: str

    resume_text: str

    candidate_name: str
    candidate_experience: int
    candidate_skills: list[str]

    required_skills: list[str]
    minimum_experience: int

    matched_skills: list[str]
    missing_skills: list[str]
    match_percentage: float
    eligible: bool
    experience_requirement_met: bool

    recommendation: str
    rejection_reason: str
    interview_questions: str

    screening_report: ScreeningReport


def load_resume(state: RecruitmentState):
    """Extract text from the candidate resume."""

    resume_text = extract_text_from_pdf(
        state["resume_path"]
    )

    return {
        "resume_text": resume_text
    }


def parse_candidate(state: RecruitmentState):
    """Extract candidate information from the resume."""

    candidate = parse_resume(
        state["resume_text"]
    )

    return {
        "candidate_name": candidate.name,
        "candidate_experience": candidate.experience,
        "candidate_skills": candidate.skills
    }


def parse_job_description(state: RecruitmentState):
    """Extract job requirements."""

    required_skills = extract_required_skills(
        state["job_description_path"]
    )

    minimum_experience = extract_minimum_experience(
        state["job_description_path"]
    )

    return {
        "required_skills": required_skills,
        "minimum_experience": minimum_experience
    }


def evaluate_candidate(state: RecruitmentState):
    """Evaluate candidate skills and experience."""

    result = job_skill_matcher.invoke(
        {
            "candidate_skills": ", ".join(
                state["candidate_skills"]
            ),
            "required_skills": ", ".join(
                state["required_skills"]
            ),
            "candidate_experience":
                state["candidate_experience"],
            "minimum_experience":
                state["minimum_experience"]
        }
    )

    experience_requirement_met = (
        state["candidate_experience"]
        >= state["minimum_experience"]
    )

    match_percentage = result["match_percentage"]

    rejection_reason = ""

    if not experience_requirement_met:

        rejection_reason = (
            f"Required experience: "
            f"{state['minimum_experience']} years; "
            f"candidate experience: "
            f"{state['candidate_experience']} years."
        )

        if result["missing_skills"]:
            rejection_reason += (
                " Missing required skills: "
                + ", ".join(result["missing_skills"])
                + "."
            )

        recommendation = (
            "Not Recommended - "
            "Experience Requirement Not Met"
        )

    elif match_percentage == 100:

        recommendation = (
            "Proceed to Technical Interview"
        )

    elif match_percentage >= 80:

        recommendation = (
            "Consider for Technical Interview"
        )

    else:

        rejection_reason = (
            "Skill match is below the required threshold."
        )

        if result["missing_skills"]:
            rejection_reason += (
                " Missing required skills: "
                + ", ".join(result["missing_skills"])
                + "."
            )

        recommendation = (
            "Not Recommended - "
            "Skill Match Too Low"
        )

    return {
        "matched_skills": result["matched_skills"],
        "missing_skills": result["missing_skills"],
        "match_percentage": match_percentage,
        "eligible": result["eligible"],
        "experience_requirement_met":
            experience_requirement_met,
        "recommendation": recommendation,
        "rejection_reason": rejection_reason
    }


def route_candidate(state: RecruitmentState):
    """Choose the next workflow step based on eligibility."""

    if state["eligible"]:
        return "generate_questions"

    return "explain_rejection"


def generate_questions(state: RecruitmentState):
    """Generate interview questions for eligible candidates."""

    questions = interview_questions.invoke(
        {
            "candidate_skills": ", ".join(
                state["candidate_skills"]
            ),
            "required_skills": ", ".join(
                state["required_skills"]
            )
        }
    )

    return {
        "interview_questions": questions
    }


def explain_rejection(state: RecruitmentState):
    """Handle candidates who do not meet requirements."""

    return {
        "interview_questions": ""
    }


def create_screening_report(state: RecruitmentState):
    """Create the final structured screening report."""

    questions_text = state.get(
        "interview_questions",
        ""
    )

    if state["eligible"]:

        questions = [
            line.split(". ", 1)[1]
            for line in questions_text.splitlines()
            if ". " in line
        ]

    else:

        questions = []

    report = ScreeningReport(
        candidate_name=state["candidate_name"],
        candidate_experience=state["candidate_experience"],
        required_experience=state["minimum_experience"],
        required_skills=state["required_skills"],
        matched_skills=state["matched_skills"],
        missing_skills=state["missing_skills"],
        skill_match_percentage=state["match_percentage"],
        experience_requirement_met=
            state["experience_requirement_met"],
        eligible=state["eligible"],
        recommendation=state["recommendation"],
        rejection_reason=state.get(
            "rejection_reason",
            ""
        ),
        interview_questions=questions
    )

    return {
        "screening_report": report
    }


def build_workflow():
    """Build and compile the LangGraph workflow."""

    graph = StateGraph(RecruitmentState)

    graph.add_node(
        "load_resume",
        load_resume
    )

    graph.add_node(
        "parse_candidate",
        parse_candidate
    )

    graph.add_node(
        "parse_job_description",
        parse_job_description
    )

    graph.add_node(
        "evaluate_candidate",
        evaluate_candidate
    )

    graph.add_node(
        "generate_questions",
        generate_questions
    )

    graph.add_node(
        "explain_rejection",
        explain_rejection
    )

    graph.add_node(
        "create_screening_report",
        create_screening_report
    )

    graph.add_edge(
        START,
        "load_resume"
    )

    graph.add_edge(
        "load_resume",
        "parse_candidate"
    )

    graph.add_edge(
        "parse_candidate",
        "parse_job_description"
    )

    graph.add_edge(
        "parse_job_description",
        "evaluate_candidate"
    )

    graph.add_conditional_edges(
        "evaluate_candidate",
        route_candidate,
        {
            "generate_questions":
                "generate_questions",

            "explain_rejection":
                "explain_rejection"
        }
    )

    graph.add_edge(
        "generate_questions",
        "create_screening_report"
    )

    graph.add_edge(
        "explain_rejection",
        "create_screening_report"
    )

    graph.add_edge(
        "create_screening_report",
        END
    )

    return graph.compile()


recruitment_workflow = build_workflow()