# code reviewer
# uses 4 chains one for bug detection, one for performance, one for documentation and one for code explanation


import os

from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnableParallel
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

model = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    api_key=os.getenv("GOOGLE_API_KEY")
)

# explain chain
explain_prompt = ChatPromptTemplate.from_template(
    """
        You are an expert python code reviewer. Explain the following code in detail.
        Here is the code:
        {code}
    """)
explain_chain = explain_prompt | model

# code review chain
review_prompt = ChatPromptTemplate.from_template(
    """
        You are an expert python code reviewer. Review the following code and provide feedback.
        Here is the code:
        {code}
    """)
review_chain = review_prompt | model

# bug detection chain
bug_prompt = ChatPromptTemplate.from_template(
    """
        You are an expert python code reviewer. Detect any bugs in the following code.
        Here is the code:
        {code}
    """)
bug_chain = bug_prompt | model 

# documentation chain 
doc_prompt = ChatPromptTemplate.from_template(
    """
        You are an expert python code reviewer. Provide documentation for the following code.
        Here is the code:
        {code}
    """)
doc_chain = doc_prompt | model


# security reviewer chain
security_prompt = ChatPromptTemplate.from_template(
    """
        You are an expert cybersecurity expert 
        analyse the code for any security vulnerabilities.
        unsafe code practices
        input validation problems 
        
        Here is the code:
        {code}
    """)
security_chain = security_prompt | model


review_chain = RunnableParallel({
    "explain": explain_chain,
    "review": review_chain,
    "bug": bug_chain,
    "doc": doc_chain,
    "security": security_chain,
})

print("Paste the code you want to review below:")

lines = []
while True:
    line = input()
    if line:
        lines.append(line)
    else:
        break
code = "\n".join(lines)

result = review_chain.invoke({"code": code})
print(result)

