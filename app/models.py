from pydantic import BaseModel
from typing import List


class Candidate(BaseModel):
    name: str
    experience: int
    skills: List[str]
    education: List[str]
    certifications: List[str]


class JobMatchResult(BaseModel):
    matched_skills: List[str]
    missing_skills: List[str]
    match_percentage: float
    eligible: bool
    candidate_experience: int
    minimum_experience: int


class ScreeningReport(BaseModel):
    candidate_name: str
    candidate_experience: int
    required_experience: int

    required_skills: List[str]
    matched_skills: List[str]
    missing_skills: List[str]

    skill_match_percentage: float
    experience_requirement_met: bool
    eligible: bool

    recommendation: str
    interview_questions: List[str]
    rejection_reason: str
