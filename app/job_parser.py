from pathlib import Path


def extract_required_skills(job_description_path: str) -> list[str]:
    """Extract required skills from a job description text file."""

    path = Path(job_description_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Job description not found: {job_description_path}"
        )

    text = path.read_text(encoding="utf-8")

    lines = text.splitlines()

    required_skills = []
    inside_required_section = False

    for line in lines:
        line = line.strip()

        if line.lower() == "required skills:":
            inside_required_section = True
            continue

        if inside_required_section:
            if line.lower().startswith("preferred skills:"):
                break

            if line.startswith("-"):
                skill = line[1:].strip()

                if skill:
                    required_skills.append(skill)

    if not required_skills:
        raise ValueError(
            "No required skills found in the job description."
        )

    return required_skills


def extract_minimum_experience(job_description_path: str) -> int:
    """Extract minimum years of experience from a job description."""

    path = Path(job_description_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Job description not found: {job_description_path}"
        )

    lines = path.read_text(encoding="utf-8").splitlines()

    for index, line in enumerate(lines):
        line = line.strip()

        if line.lower().startswith("minimum experience:"):

            # Case 1:
            # Minimum Experience: 2 years
            value = line.split(":", 1)[1].strip()

            if value:
                try:
                    return int(value.split()[0])
                except ValueError:
                    raise ValueError(
                        "Invalid minimum experience value."
                    )

            # Case 2:
            # Minimum Experience:
            # 2 years
            if index + 1 < len(lines):
                next_line = lines[index + 1].strip()

                try:
                    return int(next_line.split()[0])
                except (ValueError, IndexError):
                    raise ValueError(
                        "Invalid minimum experience value."
                    )

    raise ValueError(
        "Minimum experience not found in the job description."
    )