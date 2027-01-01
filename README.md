# SiteScribe

**Turn a few construction site notes into a clear, review-ready report draft.**

SiteScribe is a beginner-friendly generative AI project for construction documentation. Enter a project update, choose a report type, and the app finds relevant notes from its small built-in knowledge library before creating a structured draft. You can try the complete app without an AI account: demo mode is included. With an OpenAI-compatible API key, it can request a live AI-generated draft.

> **Important:** SiteScribe is a learning and writing aid, not a source of engineering or safety advice. A qualified person must verify dates, measurements, incidents, approvals, and all other project facts before a report is used.

## What you can do

- Draft daily progress, site, safety, quality, and weekly progress reports.
- Use the included construction reference notes to give drafts useful context.
- Run in offline demo mode or connect an OpenAI-compatible chat-completions API.
- Save and reopen recent reports in a local SQLite database.
- Download reports as plain-text files.
- Run the web app locally or package it in Docker.

## How it works

1. **Describe the work.** Enter a project name, report type, and site update.
2. **Find relevant notes.** The app compares the words in your update with its local construction knowledge file and ranks the closest matches.
3. **Prepare instructions.** It combines your details and the matching notes into an instruction for a language model.
4. **Create a draft.** The model responds using the configured API, or the app creates a clearly labeled sample when no API key is present.
5. **Review and save.** The report and its basic details are saved in SQLite on the machine running the app.

The included search is a small, transparent learning example: it counts words and compares them with cosine similarity. It is not a hosted vector database or a substitute for a construction professional's judgment.

## Get started

You need Python 3.10 or later and pip.

```bash
git clone https://github.com/Priyalgupta12/Generative-AI-project.git
cd Generative-AI-project

python -m venv .venv
# macOS / Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt
streamlit run streamlit_app.py
```

Open the local address shown in the terminal (normally <http://localhost:8501>). No account or API key is required to try demo mode.

### Connect an AI API (optional)

Copy `.env.example` to `.env` and replace the example key with your own:

```dotenv
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=gpt-4o-mini
OPENAI_API_URL=https://api.openai.com/v1/chat/completions
```

`OPENAI_MODEL` and `OPENAI_API_URL` are optional. The endpoint must support the OpenAI chat-completions request format. Keep `.env` private; never commit API keys. The app sends your report prompt and reference notes to the configured API provider when a key is set.

## Other ways to run it

**Terminal version:** run `python app.py --cli` and follow the prompts. Running `python app.py` by itself prints a quick usage hint.

**Run the tests:** `python -m unittest discover -s tests -v`. The tests use Python's standard library and a temporary database.

**Docker:** build and run the web app with a persistent local folder for report history:

```bash
docker build -t sitescribe .
mkdir -p sitescribe-data
docker run --rm -p 8501:8501 \
  -v "$(pwd)/sitescribe-data:/app/data" \
  -e OPENAI_API_KEY="your_api_key_here" \
  sitescribe
```

Open <http://localhost:8501>. Omit `-e OPENAI_API_KEY=...` to use demo mode. The mounted `sitescribe-data` folder keeps SQLite history when the container is replaced.

**Deploy to Streamlit Community Cloud:** push this repository to GitHub, create a new app pointing to `streamlit_app.py`, and add `OPENAI_API_KEY` (and optionally the model and URL) in the app's secrets settings. Secrets are not committed to this repository. For hosting that must retain report history across restarts, configure a persistent disk and set `SITE_SCRIBE_DB` to a file on that disk; ephemeral hosting storage may be reset.

## Configuration

| Variable | Purpose | Default |
| --- | --- | --- |
| `OPENAI_API_KEY` | Enables live AI generation; leave unset for demo mode. | Not set |
| `OPENAI_MODEL` | Chat-completions model name. | `gpt-4o-mini` |
| `OPENAI_API_URL` | OpenAI-compatible chat-completions endpoint. | `https://api.openai.com/v1/chat/completions` |
| `SITE_SCRIBE_DB` | SQLite report-history file location. | `data/report_history.sqlite3` |

## Project map

```text
.
├── app.py                    Shared application logic and terminal entry point
├── streamlit_app.py          Browser interface
├── database.py               SQLite report-history functions
├── knowledge_base.py         Loads the local reference notes
├── vector_store.py           Simple word-count search and similarity ranking
├── prompts.py                Instructions used to prepare report drafts
├── llm_client.py             API request and offline demo response
├── data/
│   └── construction_knowledge.json
├── tests/
│   └── test_project.py
├── Dockerfile                Container setup for deployment
└── requirements.txt          Python package list
```

## Plain-English glossary

- **Generative AI (GenAI):** software that uses a language model to produce new text from instructions.
- **Prompt:** the instructions and project details sent to the language model.
- **Knowledge base:** the small set of local construction notes used as background.
- **Similarity search:** ranking those notes by how many words they share with your update.
- **API key:** a private credential that permits requests to an AI service; this project does not need one in demo mode.
- **SQLite:** a lightweight database stored as a file, used here to keep report history.

## Current limitations

This is a portfolio and learning project, not a production document-control system. Search is based on word overlap, report history is stored locally, there are no user accounts, and API usage may incur provider charges. Review every draft and do not enter sensitive project information unless your deployment and AI provider are approved for it.
