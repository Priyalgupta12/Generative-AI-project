import os
import sys
from pathlib import Path

from knowledge_base import load_documents
from llm_client import generate_text
from prompts import build_messages
from vector_store import SimpleVectorDB


PROJECT_DIR = Path(__file__).resolve().parent
DATA_FILE = PROJECT_DIR / "data" / "construction_knowledge.json"


def load_env_file(env_file=Path(".env")):
    env_file = Path(env_file)
    if not env_file.is_absolute():
        env_file = PROJECT_DIR / env_file

    if not env_file.exists():
        return

    with env_file.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()

            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip("\"'")
            if key:
                os.environ.setdefault(key, value)


def ask_user_inputs():
    print("\nConstruction Content Generator")
    print("-" * 32)

    topic = input("Enter the topic: ").strip()
    document_type = input("Enter document type (example: Site Report): ").strip()
    project_name = input("Enter project name: ").strip()
    tone = input("Enter tone (example: professional, formal): ").strip() or "professional"

    return {
        "topic": topic,
        "document_type": document_type or "Site Report",
        "project_name": project_name or "Construction Project",
        "tone": tone,
    }


def generate_construction_content(user_input, top_k=3):
    documents = load_documents(DATA_FILE)
    vector_db = SimpleVectorDB(documents)
    relevant_docs = vector_db.search(user_input["topic"], top_k=top_k)
    messages = build_messages(user_input=user_input, relevant_docs=relevant_docs)
    result = generate_text(messages)

    return result, relevant_docs


def main():
    load_env_file()

    if "--cli" not in sys.argv:
        print("This file is the shared backend module for the project.")
        print("To run the web app, use:")
        print("  streamlit run streamlit_app.py")
        print("\nIf you want the terminal version instead, run:")
        print("  python3 app.py --cli")
        return

    user_input = ask_user_inputs()
    if not user_input["topic"]:
        print("A topic is required to generate a report.")
        return

    result, _ = generate_construction_content(user_input)

    print("\nGenerated Output")
    print("-" * 32)
    print(result)


if __name__ == "__main__":
    main()
