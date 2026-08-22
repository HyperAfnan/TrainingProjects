from langchain_core.prompts import ChatPromptTemplate

resume_prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system", 
            """
                You are a expert ATS Resume Reviewer.
                Your task is to evaluate the resumes.

                Evaluate:
                    - ATS Score
                    - Technical Skills
                    - Communication Skills
                    - Strengths
                    - Missing Skills
                    - Grammer
                    - Resume Summary
                    - Improvement
                    - Recommendations

                Return structured output.

            """
        ),
        ("human", 
            """
            {resume}
            """
        ),
    ]
)
