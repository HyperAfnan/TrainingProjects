import streamlit as st
from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

template = """
Please summarize the research paper titled "{paper_input}" with the following specifications:

Explaination Style: {style_input}
Explaination Length: {length_input}

**IMPORTANT: Provide your response in clean Markdown format. Do NOT output JSON.**

1. Mathematical Details:
    - Include relevant mathematical equations if present in the paper
    - Explain the mathematical concepts using simple, intuitive code snippets where applicable

2. Analogies
    - Use relatable analogies to simplify complex ideas.

If certain information is not available in the paper, respond with
"insufficient information available"

Ensure the summary is clear, accurate and aligned with the provided style and length.
Format your entire response as readable Markdown text with proper headings, lists, and formatting.
"""

paper_input = st.selectbox(
    "Select Research Paper Name",
    [
        "Select...",
        "Attention is All You Need",
        "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
        "Diffusion Models: A Comprehensive Survey",
    ],
)

style_input = st.selectbox(
    "Select Explanation Style",
    [
        "Beginner-Friendly",
        "Technical",
        "Code-Oriented",
    ],
)

length_input = st.selectbox(
    "Select Explanation Length",
    [
        "Short (1-2 paragraphs)",
        "Medium (3-4 paragraphs)",
        "Long (5+ paragraphs)",
    ],
)

prompt = PromptTemplate.from_template(template)

st.title("Prompt demo application")

API_KEY = "AQ.Ab8RN6LMDOMgMVtf3RXPsIMHnNh4l_WJH_y7qdsIfIerkOwAug"

if st.button("Generate"):
    if paper_input == "Select...":
        st.warning("Please select a research paper first!")
    else:
        user_input = prompt.invoke(
            {
                "paper_input": paper_input,
                "style_input": style_input,
                "length_input": length_input,
            }
        )

        llm = ChatGoogleGenerativeAI(
            model="gemini-3.5-flash-lite", temperature=0, api_key=API_KEY
        )
        response = llm.invoke(user_input)
        st.markdown(response.content)
