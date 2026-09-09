# AI HR Recruitment Assistant

An AI-powered HR recruitment assistant that automates candidate screening, job matching, interview-question generation, and HR policy assistance.

The application combines LangChain, LangGraph, Ollama, FAISS, RAG, Pydantic, and Flask into a complete recruitment workflow.

---

## Features

### 1. Candidate Resume Parsing

- Accepts candidate resumes in PDF format.
- Extracts resume text using PyMuPDF.
- Extracts structured candidate information:
    - Name
    - Work experience
    - Technical skills
    - Education
    - Certifications

### 2. Job Description Parsing

Extracts:

- Required technical skills
- Minimum years of experience

### 3. Candidate Skill Matching

Compares candidate skills with the required skills in the job description.

The system calculates:

- Matched skills
- Missing skills
- Skill match percentage

Skill aliases such as DSA and Data Structures and Algorithms are normalized during matching.

### 4. Experience Eligibility

The system compares the candidate's actual work experience with the minimum experience required by the job.

Education duration is not counted as work experience.

### 5. Candidate Recommendation

Candidates are evaluated using both skill and experience requirements.

Possible recommendations include:

- Proceed to Technical Interview
- Consider for Technical Interview
- Not Recommended - Skill Match Too Low
- Not Recommended - Experience Requirement Not Met

### 6. Interview Question Generation

For eligible candidates, the system generates interview questions based on the skills required by the selected job.

### 7. HR Policy Assistant

Recruiters can ask questions about company HR policies.

Example:

> What is the sick leave policy?

The system retrieves relevant information from the HR knowledge base and generates a grounded response.

### 8. Retrieval-Augmented Generation (RAG)

The HR Policy Assistant uses:

- Ollama embeddings
- FAISS vector database
- Document chunking
- Similarity search
- Local LLM generation

The knowledge base currently contains HR policy and employee handbook documents.

### 9. LangGraph Workflow

Candidate screening is implemented as a LangGraph workflow.

```text
START
  |
  v
Load Resume
  |
  v
Parse Candidate
  |
  v
Parse Job Description
  |
  v
Evaluate Candidate
  |
  +----------------------+
  |                      |
Eligible              Not Eligible
  |                      |
  v                      v
Generate Questions   Explain Rejection
  |                      |
  +----------+-----------+
             |
             v
      Create Screening Report
             |
             v
            END