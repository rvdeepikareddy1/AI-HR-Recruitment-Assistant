from pathlib import Path

from langchain_community.document_loaders import TextLoader
from langchain_ollama import OllamaEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_text_splitters import RecursiveCharacterTextSplitter


DOCUMENTS_DIR = Path(__file__).resolve().parent.parent / "documents"
VECTOR_DB_DIR = Path(__file__).resolve().parent.parent / "data" / "hr_vector_db"


def create_vector_db():
    documents = []

    for file_path in DOCUMENTS_DIR.glob("*.txt"):
        loader = TextLoader(str(file_path), encoding="utf-8")
        documents.extend(loader.load())

    if not documents:
        raise ValueError("No HR documents found.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    chunks = splitter.split_documents(documents)

    print(f"Loaded {len(documents)} documents")
    print(f"Created {len(chunks)} chunks")

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    vector_db = FAISS.from_documents(
        chunks,
        embeddings
    )

    VECTOR_DB_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    vector_db.save_local(str(VECTOR_DB_DIR))

    print("FAISS vector database created successfully.")

    return vector_db


def load_vector_db():
    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    if not VECTOR_DB_DIR.exists():
        return create_vector_db()

    return FAISS.load_local(
        str(VECTOR_DB_DIR),
        embeddings,
        allow_dangerous_deserialization=True
    )


def search_hr_documents(question: str, k: int = 3):
    vector_db = load_vector_db()

    documents = vector_db.similarity_search(
        question,
        k=k
    )

    return documents


if __name__ == "__main__":
    results = search_hr_documents(
        "What does the employee handbook say about leave?",
        k=3
    )

    print("\nRetrieved documents:\n")

    for document in results:
        print("-" * 50)
        print(document.page_content)