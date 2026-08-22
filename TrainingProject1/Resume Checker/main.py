import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from prompts import resume_prompt
from resume_types import Resume

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite", google_api_key=os.getenv("GOOGLE_API_KEY")
)

structured_llm = llm.with_structured_output(Resume)

chain = resume_prompt | structured_llm

resume_text = """
# Mohammad Afnan

**Email:** [mohammad.afnan@example.com](mailto:mohammad.afnan@example.com)
**Phone:** +91 98765 43210
**Location:** Punjab, India
**GitHub:** github.com/HyperAfnan

## Professional Summary

Motivated Computer Science student with an interest in full-stack development, mobile applications, and problem solving. Experienced with building modern web applications using React, Node.js, and SQL/NoSQL databases. Passionate about learning new technologies and creating user-friendly software.

## Education

**Bachelor of Technology in Computer Science**
ABC Institute of Technology
2024 – Present

## Technical Skills

* Languages: Java, JavaScript, TypeScript, Python, C
* Frontend: React, HTML, CSS, Tailwind CSS
* Backend: Node.js, Express.js
* Databases: MySQL, MongoDB
* Tools: Git, GitHub, Docker, VS Code

## Projects

**Task Manager Web App**

* Developed a full-stack task management application using React and Express.
* Implemented user authentication and CRUD operations.
* Designed a responsive interface for desktop and mobile devices.

**Weather Dashboard**

* Built a weather application using a public API.
* Displayed current weather and 5-day forecasts.
* Added search history and responsive design.

## Achievements

* Solved 300+ coding problems on online platforms.
* Participated in college hackathons and coding competitions.

## Certifications

* Introduction to Web Development
* SQL for Beginners

## Languages

* English
* Hindi

## Interests

Web Development, Open Source, UI/UX Design, Artificial Intelligence
"""

response = chain.invoke({"resume": resume_text})
print(response.ats_score)
