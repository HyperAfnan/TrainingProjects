# Blog Generator 


# Uses model to generate a title for a topic and write a blog on the title 

import os

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
)
parser = StrOutputParser()
title_prompt = ChatPromptTemplate.from_template("write a title for the topic {topic}")
blog_prompt = ChatPromptTemplate.from_template("write a blog on the title {title}")

title = title_prompt | model | parser
blog = blog_prompt | model | parser

title_result = title.invoke({"topic": "Generative AI"})
blog_result = blog.invoke({"title": title_result})

print("Title:", title_result)
print("Blog:", blog_result)
