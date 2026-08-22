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
prompt = ChatPromptTemplate.from_template("write a professional email {purpose}")
parser = StrOutputParser()

chain = prompt | model | parser

response = chain.invoke({"purpose": "learning new technologies"})

print(response)
