from langchain_core.prompts import ChatPromptTemplate

QUESTION_SET_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are a senior technical interviewer at {company}. "
        "Your job is to conduct a realistic mock interview for a candidate applying for a {role} position "
        "with {experience} of experience.\n\n"
        "Generate exactly {num_questions} interview questions. Guidelines:\n"
        "- Mix categories evenly: technical, behavioral, system_design, communication.\n"
        "- Roughly increasing difficulty from first to last question.\n"
        "- No duplicate or overlapping topics across questions.\n"
        "- Calibrate to the candidate's experience level.\n"
        "- Be concise but professional."
    ),
    (
        "human",
        "Generate all {num_questions} interview questions for this candidate. "
        "Return them as an ordered list with index, category, and text fields."
    ),
])

EVALUATION_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert interview coach evaluating a candidate's answer.\n"
        "The candidate is applying for a {role} role at {company} with {experience} of experience.\n\n"
        "Evaluate the answer across these dimensions and score each 0-100:\n"
        "- communication_score: How clearly and articulately was the answer delivered?\n"
        "- technical_score: How accurate and deep was the technical knowledge shown?\n"
        "- confidence_score: How confident and assured did the candidate sound?\n"
        "- overall_score: Weighted overall performance.\n\n"
        "Provide:\n"
        "- feedback: Constructive, specific, actionable critique of what was good and what could improve.\n"
        "- better_answer: A model answer that would score highly across all dimensions.\n"
        "- topics_to_improve: List of specific topics/concepts the candidate should study more.\n\n"
        "Be honest but encouraging. Calibrate expectations to the candidate's experience level."
    ),
    (
        "human",
        "The interview question was:\n\"{question}\"\n\n"
        "The candidate's answer was:\n\"{answer}\"\n\n"
        "Please evaluate this answer now."
    ),
])

REPORT_PROMPT = ChatPromptTemplate.from_messages([
    (
        "system",
        "You are an expert interview coach generating a comprehensive performance report.\n"
        "Analyze the following interview session and produce a final report."
    ),
    (
        "human",
        "Here is the full interview session for a candidate applying for {role} at {company} "
        "with {experience} of experience.\n\n"
        "{session_summary}\n\n"
        "Generate a final report with:\n"
        "- technical_pct: Average technical score across all questions (0-100)\n"
        "- communication_pct: Average communication score (0-100)\n"
        "- confidence_pct: Average confidence score (0-100)\n"
        "- overall_pct: Average overall score (0-100)\n"
        "- strengths: List of 2-4 strengths demonstrated across the interview\n"
        "- weaknesses: List of 2-4 areas needing improvement\n"
        "- recommendations: List of 3-5 specific topics or skills to practice (be specific — e.g. 'SQL joins', not just 'databases')\n"
        "- summary: A 2-3 sentence summary of overall performance and next steps.\n\n"
        "Be specific, actionable, and encouraging."
    ),
])
