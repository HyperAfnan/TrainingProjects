# import streamlit as st

# from langchain_core.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel

# API_KEY = "AQ.Ab8RN6LMDOMgMVtf3RXPsIMHnNh4l_WJH_y7qdsIfIerkOwAug"

# # user_input = "Explain AI"

# llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", google_api_key=API_KEY)

# result = llm.invoke(user_input)

# print(result.content)


class Review(BaseModel):
    summary: int
    sentiment: int


def Display(review: Review):
    print(f"Summary: {review.summary}, Sentiment: {review.sentiment}")


Display(Review(summary="30 ssdfjksn", sentiment=5))


# prompt = "Rahul has passed the exam with 95% marks and at the age of 20"

# structured_output = llm.with_structured_output(Person)

# result = structured_output.invoke(prompt)

# print(result)
