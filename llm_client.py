import json
import os
from urllib import error, request


DEFAULT_MODEL = "gpt-4o-mini"
DEFAULT_API_URL = "https://api.openai.com/v1/chat/completions"


def _extract_value(prompt_text, label):
    for line in prompt_text.splitlines():
        if line.startswith(f"{label}:"):
            return line.split(":", 1)[1].strip()
    return ""


def _fallback_response(messages):
    user_prompt = messages[-1]["content"]
    project_name = _extract_value(user_prompt, "Project Name") or "Construction Project"
    topic = _extract_value(user_prompt, "Topic") or "General site activity"
    document_type = "Construction Report"

    first_line = user_prompt.splitlines()[0].strip()
    if first_line.lower().startswith("generate a "):
        document_type = first_line.replace("Generate a ", "", 1).strip(".")
        document_type = document_type.replace(" for the construction project below", "").strip()

    return (
        "LLM API key not found, so the app is running in demo mode.\n\n"
        f"{document_type}: {topic.title()}\n\n"
        f"Project: {project_name}\n"
        "Date: [Add Date]\n"
        "Prepared By: Site Engineer\n\n"
        "1. Work Summary\n"
        f"The site team carried out work related to {topic}. Activities were completed as per the planned schedule, with focus on productivity and coordination.\n\n"
        "2. Safety Update\n"
        "- PPE compliance was checked before work started.\n"
        "- Toolbox talk was conducted for the workforce.\n"
        "- No major safety incident was reported during the shift.\n\n"
        "3. Quality Update\n"
        "- Workmanship was visually inspected.\n"
        "- Material usage and execution were reviewed as per site requirements.\n"
        "- Any non-conformance should be recorded and corrected promptly.\n\n"
        "4. Progress Status\n"
        "- Planned activity: In progress\n"
        "- Delay status: No major delay reported\n"
        "- Next step: Continue related site activities and update the supervisor\n\n"
        "5. Remarks\n"
        "This is a sample offline draft generated without a live LLM API call.\n\n"
        "Add your OpenAI API key in the OPENAI_API_KEY environment variable or `.env` file "
        "to generate a full AI response."
    )


def generate_text(messages):
    api_key = os.getenv("OPENAI_API_KEY")
    api_url = os.getenv("OPENAI_API_URL", DEFAULT_API_URL)
    model = os.getenv("OPENAI_MODEL", DEFAULT_MODEL)

    if not api_key:
        return _fallback_response(messages)

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.4,
    }

    data = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    api_request = request.Request(api_url, data=data, headers=headers, method="POST")

    try:
        with request.urlopen(api_request, timeout=60) as response:
            body = json.loads(response.read().decode("utf-8"))
            content = body["choices"][0]["message"]["content"].strip()
            if not content:
                raise RuntimeError("The language model returned an empty response.")
            return content
    except error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="ignore")
        raise RuntimeError(
            f"Language model request failed with status {exc.code}: {details}"
        ) from exc
    except error.URLError as exc:
        raise RuntimeError(f"Could not connect to the language model API: {exc.reason}") from exc
    except (AttributeError, KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
        raise RuntimeError("The language model API returned an unexpected response.") from exc
