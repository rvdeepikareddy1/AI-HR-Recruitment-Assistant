from pathlib import Path

from .workflow import recruitment_workflow


def print_screening_report(result: dict):
    """Print the candidate screening report."""

    print("\n")
    print("=" * 55)
    print("CANDIDATE SCREENING REPORT")
    print("=" * 55)

    print("\nCandidate Information")
    print("-------------------------")
    print(f"Name: {result['candidate_name']}")
    print(f"Experience: {result['candidate_experience']} years")

    print("\nJob Requirements")
    print("-------------------------")
    print(
        "Required Skills: "
        + ", ".join(result["required_skills"])
    )
    print(
        f"Minimum Experience: "
        f"{result['minimum_experience']} years"
    )

    print("\nSkill Analysis")
    print("-------------------------")

    matched = result["matched_skills"]

    if matched:
        print(
            "Matched Skills: "
            + ", ".join(matched)
        )
    else:
        print("Matched Skills: None")

    missing = result["missing_skills"]

    if missing:
        print(
            "Missing Skills: "
            + ", ".join(missing)
        )
    else:
        print("Missing Skills: None")

    print(
        f"Skill Match: "
        f"{result['match_percentage']}%"
    )

    print("\nExperience Analysis")
    print("-------------------------")
    print(
        f"Candidate Experience: "
        f"{result['candidate_experience']} years"
    )
    print(
        f"Required Experience: "
        f"{result['minimum_experience']} years"
    )

    if result["experience_requirement_met"]:
        print("Experience Requirement: Satisfied")
    else:
        print("Experience Requirement: Not Satisfied")

    print("\nFinal Recommendation")
    print("-------------------------")
    print(result["recommendation"])

    print("\nInterview Questions")
    print("-------------------------")
    print(result["interview_questions"])

    print("\n" + "=" * 55)


def run_screening(resume_path: str, job_description_path: str):
    """Run the complete LangGraph recruitment workflow."""

    resume = Path(resume_path)
    job_description = Path(job_description_path)

    if not resume.exists():
        print(f"Resume not found: {resume_path}")
        return

    if not job_description.exists():
        print(
            f"Job description not found: "
            f"{job_description_path}"
        )
        return

    initial_state = {
        "resume_path": str(resume),
        "job_description_path": str(job_description)
    }

    result = recruitment_workflow.invoke(
        initial_state
    )

    print_screening_report(result)


def main():
    print("=" * 50)
    print("AI HR Recruitment Assistant")
    print("Type 'exit' to stop")
    print("=" * 50)

    while True:
        user_input = input("\nYou: ").strip()

        if user_input.lower() == "exit":
            print("Goodbye!")
            break

        if user_input.lower().startswith("match:"):
            command = user_input[6:].strip()

            try:
                resume_path, job_description_path = [
                    item.strip()
                    for item in command.split("|", 1)
                ]

                run_screening(
                    resume_path,
                    job_description_path
                )

            except ValueError:
                print(
                    "Invalid format.\n"
                    "Use:\n"
                    "match: resume.pdf | "
                    "documents/SoftwareEngineerJD.txt"
                )

        else:
            print(
                "Unknown command.\n"
                "Use:\n"
                "match: resume.pdf | "
                "documents/SoftwareEngineerJD.txt"
            )


if __name__ == "__main__":
    main()