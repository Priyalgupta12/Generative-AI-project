# Construction Content Generator

This is a simple GenAI project for construction professionals.
It takes a basic topic from the user, searches a small construction knowledge base, and generates a professional draft such as a site report.

The project is intentionally kept simple so it is easy to understand for a Python beginner.

## Features

- Simple command-line interface
- Simple Streamlit web app UI
- Small local knowledge base
- Basic vector search using cosine similarity
- Prompt engineering for professional construction outputs
- OpenAI-compatible API support
- Fallback demo mode if no API key is added

## Project Structure

```text
genai/
├── app.py
├── knowledge_base.py
├── llm_client.py
├── prompts.py
├── streamlit_app.py
├── vector_store.py
├── requirements.txt
├── .env.example
└── data/
    └── construction_knowledge.json
```

## How It Works

1. User enters a topic and document details.
2. The app loads construction knowledge from a JSON file.
3. A simple vector search finds the most relevant content.
4. The prompt is built using user input plus retrieved context.
5. The LLM generates the final professional draft.

## Setup

### 1. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Add your API key

Copy the example environment file:

```bash
cp .env.example .env
```

Then add your OpenAI API key in `.env` or export it directly:

```bash
export OPENAI_API_KEY="your_api_key_here"
```

The app automatically reads values from the `.env` file when it starts.

Optional environment variables:

- `OPENAI_MODEL`
- `OPENAI_API_URL`

## Run the Project

### Command Line Version

```bash
python3 app.py
```

### Streamlit Web App

```bash
streamlit run streamlit_app.py
```

This will open the app in your browser, usually at:

```text
http://localhost:8501
```

## Example Use Case

- Topic: Concrete slab casting progress
- Document Type: Site Report
- Project Name: Metro Tower Phase 1
- Tone: Professional

## Notes

- If you do not set `OPENAI_API_KEY`, the app still runs in demo mode.
- The vector database in this project is a simple custom Python implementation for learning purposes.
- You can expand `data/construction_knowledge.json` with more construction knowledge later.
- The Streamlit app reuses the same backend logic as the command-line version.
