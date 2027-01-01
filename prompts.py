def build_messages(user_input, relevant_docs):
    context_lines = []

    for item in relevant_docs:
        doc = item["document"]
        context_lines.append(f"Title: {doc['title']}")
        context_lines.append(f"Content: {doc['content']}")
        context_lines.append("")

    context_text = "\n".join(context_lines).strip()

    system_prompt = (
        "You are a construction documentation assistant. "
        "Create clear, practical, and professional construction content. "
        "Use simple but industry-appropriate language, structured formatting, "
        "and a consistent tone. Never invent measurements, dates, test results, "
        "incidents, approvals, or other site facts; use a clear placeholder when "
        "the user has not supplied a fact."
    )

    user_prompt = f"""
Generate a {user_input["document_type"]} for the construction project below.

Project Name: {user_input["project_name"]}
Topic: {user_input["topic"]}
Tone: {user_input["tone"]}

Use the following knowledge context when relevant:
{context_text}

Requirements:
1. Add a proper title.
2. Keep the writing professional and construction-focused.
3. Use headings and bullet points where helpful.
4. Mention safety, quality, and progress tracking when appropriate.
5. Make the output practical and ready to use.
6. Clearly label any missing site-specific information as a placeholder for review.
""".strip()

    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt},
    ]
