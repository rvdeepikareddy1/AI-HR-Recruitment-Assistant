from pathlib import Path

from flask import Flask, render_template, request

from .workflow import recruitment_workflow
from .tools import company_policy_search


app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent.parent
UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)


@app.route("/", methods=["GET", "POST"])
def index():
    report = None
    error = None

    if request.method == "POST":

        resume = request.files.get("resume")
        job_description = request.files.get("job_description")

        if not resume or not resume.filename:
            error = "Please upload a resume PDF."

        elif not job_description or not job_description.filename:
            error = "Please upload a job description text file."

        else:
            try:
                resume_path = UPLOAD_DIR / resume.filename
                job_path = UPLOAD_DIR / job_description.filename

                resume.save(resume_path)
                job_description.save(job_path)

                print("\nStarting candidate screening...")

                result = recruitment_workflow.invoke(
                    {
                        "resume_path": str(resume_path),
                        "job_description_path": str(job_path)
                    }
                )

                report = result["screening_report"]

                print("Candidate screening completed successfully.")

            except Exception as exc:
                print("\nERROR:")
                print(exc)

                error = (
                    "An error occurred while screening the candidate: "
                    + str(exc)
                )

    return render_template(
        "index.html",
        report=report,
        error=error,
        policy_answer=None,
        policy_question=None
    )


@app.route("/policy", methods=["POST"])
def policy():
    policy_question = request.form.get(
        "policy_question",
        ""
    ).strip()

    policy_answer = None
    error = None

    if not policy_question:
        error = "Please enter an HR policy question."

    else:
        try:
            print("\nSearching HR policy documents...")

            policy_answer = company_policy_search.invoke(
                {
                    "question": policy_question
                }
            )

            print("HR policy search completed successfully.")

        except Exception as exc:
            print("\nPOLICY ERROR:")
            print(exc)

            error = (
                "An error occurred while searching HR policies: "
                + str(exc)
            )

    return render_template(
        "index.html",
        report=None,
        error=error,
        policy_answer=policy_answer,
        policy_question=policy_question
    )


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        threaded=True
    )