import streamlit as st

from app import generate_construction_content, load_env_file


st.set_page_config(
    page_title="Construction Content Generator",
    page_icon="🏗️",
    layout="wide",
)


def main():
    load_env_file()

    st.title("Construction Content Generator")
    st.write(
        "Generate professional construction documents like site reports using "
        "simple prompt engineering and a small local knowledge base."
    )

    with st.sidebar:
        st.subheader("About")
        st.write("This beginner-friendly app retrieves construction knowledge and sends it to an LLM.")
        st.info("If no API key is set, the app runs in demo mode.")

    left_column, right_column = st.columns([1, 1.2])

    with left_column:
        st.subheader("Input Details")

        with st.form("generator_form"):
            topic = st.text_area(
                "Topic",
                placeholder="Example: Concrete slab casting progress",
                height=120,
            )
            document_type = st.selectbox(
                "Document Type",
                ["Site Report", "Daily Progress Report", "Safety Report", "Quality Report"],
            )
            project_name = st.text_input("Project Name", value="Construction Project")
            tone = st.selectbox("Tone", ["Professional", "Formal", "Concise"])
            generate_button = st.form_submit_button("Generate Content")

    with right_column:
        st.subheader("Generated Output")

        if generate_button:
            if not topic.strip():
                st.warning("Please enter a topic before generating content.")
                return

            user_input = {
                "topic": topic.strip(),
                "document_type": document_type,
                "project_name": project_name.strip() or "Construction Project",
                "tone": tone,
            }

            with st.spinner("Generating construction content..."):
                result, relevant_docs = generate_construction_content(user_input)

            st.success("Content generated successfully.")
            st.text_area("Result", result, height=420)

            with st.expander("Retrieved Knowledge Context"):
                for item in relevant_docs:
                    doc = item["document"]
                    score = round(item["score"], 3)
                    st.markdown(f"**{doc['title']}**")
                    st.write(doc["content"])
                    st.caption(f"Similarity score: {score}")
        else:
            st.info("Fill the form and click Generate Content.")


if __name__ == "__main__":
    main()
