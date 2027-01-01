import os

import streamlit as st

from app import generate_construction_content, load_env_file
from database import get_report, init_db, list_reports, save_report


st.set_page_config(
    page_title="SiteScribe | Construction Report Studio",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp { background: #f5f7f8; }
    .block-container { max-width: 1180px; padding-top: 2rem; }
    .hero {
        padding: 2rem 2.2rem;
        border-radius: 18px;
        color: #f8fafc;
        background: linear-gradient(115deg, #12343b 0%, #1d5b5b 68%, #2c7770 100%);
        margin-bottom: 1.4rem;
    }
    .hero h1 { color: #ffffff; margin: 0.2rem 0 0.55rem; }
    .hero p { color: #d7e9e7; font-size: 1.05rem; margin-bottom: 0; }
    .eyebrow {
        color: #f4c66a;
        font-size: 0.75rem;
        font-weight: 700;
        letter-spacing: 0.13em;
        text-transform: uppercase;
    }
    [data-testid="stMetric"] {
        background: #ffffff;
        border: 1px solid #e4e9eb;
        border-radius: 12px;
        padding: 0.8rem 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

load_env_file()
init_db()

with st.sidebar:
    st.markdown("## 🏗️ SiteScribe")
    st.caption("Construction Report Studio")
    st.divider()
    st.markdown("**A practical project, in plain language**")
    st.write(
        "SiteScribe turns a short site note into a structured report. "
        "It looks up relevant construction guidance, then drafts content "
        "for a person to review."
    )
    if os.getenv("OPENAI_API_KEY"):
        st.success("AI connection configured")
    else:
        st.info("Demo mode · no API key needed")
    st.caption("AI drafts can be incomplete. Verify site facts before use.")

st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">Construction documentation · made simpler</div>
      <h1>From site notes to clear reports.</h1>
      <p>Draft consistent project updates with a little help from generative AI.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

metric_columns = st.columns(3)
with metric_columns[0]:
    st.metric("Knowledge sources", "5", "Included with the project")
with metric_columns[1]:
    st.metric("Report history", "Private to this app", "Stored in SQLite")
with metric_columns[2]:
    st.metric("Getting started", "No key required", "Demo mode included")

st.write("")
input_column, output_column = st.columns([0.92, 1.08], gap="large")

with input_column:
    st.subheader("Create a report")
    st.caption("Share the key details. Add only facts you have verified.")

    with st.form("report_form"):
        project_name = st.text_input(
            "Project name",
            value="My Construction Project",
            placeholder="e.g. Northside Community Centre",
        )
        document_type = st.selectbox(
            "Report type",
            [
                "Daily Progress Report",
                "Site Report",
                "Safety Report",
                "Quality Report",
                "Weekly Progress Update",
            ],
        )
        topic = st.text_area(
            "What happened on site?",
            placeholder=(
                "Example: The team placed concrete for the ground-floor slab. "
                "Mention completed work, any issue, and the next step."
            ),
            height=145,
            help="A few specific sentences usually produce a more useful draft.",
        )
        tone = st.selectbox("Writing style", ["Professional", "Formal", "Concise"])
        submitted = st.form_submit_button(
            "✨  Generate report",
            type="primary",
            use_container_width=True,
        )

    if submitted:
        if not topic.strip():
            st.warning("Add a short site update before generating a report.")
        else:
            user_input = {
                "project_name": project_name.strip() or "My Construction Project",
                "document_type": document_type,
                "topic": topic.strip(),
                "tone": tone,
            }
            try:
                with st.spinner("Putting your report together..."):
                    report, sources = generate_construction_content(user_input)
                    mode = "AI-assisted" if os.getenv("OPENAI_API_KEY") else "Demo"
                    report_id = save_report(user_input, report, mode)
                st.session_state["current_report"] = {
                    "id": report_id,
                    "content": report,
                    "sources": sources,
                    "mode": mode,
                }
            except RuntimeError as exc:
                st.error(f"Could not generate the report. {exc}")

with output_column:
    st.subheader("Your report")
    current_report = st.session_state.get("current_report")

    if current_report:
        st.caption(
            f"Report #{current_report['id']} · {current_report['mode']} draft"
        )
        st.text_area(
            "Generated report text",
            value=current_report["content"],
            height=405,
            label_visibility="collapsed",
        )
        st.download_button(
            "Download report (.txt)",
            data=current_report["content"],
            file_name=f"sitescribe-report-{current_report['id']}.txt",
            mime="text/plain",
            use_container_width=True,
        )
        with st.expander("How this draft was informed"):
            for item in current_report["sources"]:
                document = item["document"]
                st.markdown(f"**{document['title']}**")
                st.write(document["content"])
                st.caption(f"Text similarity: {item['score']:.2f}")
            st.caption(
                "These are reference notes, not project-specific approvals or instructions."
            )
    else:
        st.info(
            "Your generated report will appear here. Try a short progress update "
            "to see how the draft is structured."
        )
        st.markdown(
            """
            **A useful input might include**

            - Work completed and its location
            - A verified issue, delay, or safety observation
            - Materials or equipment that matter
            - The next planned activity

            Missing project details are left for you to confirm.
            """
        )

st.divider()
st.subheader("Recent reports")
st.caption("Saved on this installation so you can reopen recent drafts.")

reports = list_reports(limit=8)
if reports:
    report_labels = {
        report["id"]: (
            f"#{report['id']} · {report['document_type']} · "
            f"{report['project_name']} · {report['created_at']}"
        )
        for report in reports
    }
    selected_id = st.selectbox(
        "Open a saved report",
        options=[report["id"] for report in reports],
        format_func=report_labels.get,
        label_visibility="collapsed",
    )
    saved_report = get_report(selected_id)
    if saved_report:
        st.markdown(
            f"**{saved_report['document_type']} · {saved_report['project_name']}**"
        )
        st.text_area(
            "Saved report text",
            value=saved_report["content"],
            height=250,
            key=f"saved_report_{saved_report['id']}",
        )
        st.download_button(
            "Download saved report (.txt)",
            data=saved_report["content"],
            file_name=f"sitescribe-report-{saved_report['id']}.txt",
            mime="text/plain",
            key=f"download_saved_{saved_report['id']}",
        )
else:
    st.write("No reports saved yet. Your first report will show up here.")

st.caption(
    "SiteScribe is a learning and documentation aid, not a substitute for "
    "site supervision, engineering review, or safety procedures."
)
