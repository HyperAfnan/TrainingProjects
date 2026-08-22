import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableBranch
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GOOGLE_API_KEY")
)

# Explain chain
explain_prompt = ChatPromptTemplate.from_template(
        """
            You are an expert teacher
            Explain the given topic in simple language

            Topic: {topic}
        """)
explain_chain = explain_prompt | model


# Quiz chain
quiz_prompt = ChatPromptTemplate.from_template(
        """
            You are an expert teacher
            Create 5 mcq questions based on the given topic

            Topic: {topic}
        """)
quiz_chain = quiz_prompt | model


# Summery Chain
summary_prompt = ChatPromptTemplate.from_template(
        """
            You are an expert teacher
            Create a summary of the given topic

            Topic: {topic}
        """)
summary_chain = summary_prompt | model


assistant_chain = RunnableBranch(
    (lambda x: "explain" in x["topic"].lower(), explain_chain),
    (lambda x: "quiz" in x["topic"].lower(), quiz_chain),
    (lambda x: "summary" in x["topic"].lower(), summary_chain),
    summary_chain,
)

while True:
    topic = input("Enter a topic: ")
    result = assistant_chain.invoke({"topic": topic})
    print(result)