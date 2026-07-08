import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load .env variables
load_dotenv()

# Configure Gemini
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))


class LLMService:

    # Load Gemini once
    model = genai.GenerativeModel("gemini-2.5-flash")

    @classmethod
    def generate_answer(cls, question, context):
        """
        Generate an AI answer from retrieved research paper context.
        """

        prompt = f"""
You are ResearchMate AI, an expert research assistant.

You must answer ONLY using the provided research paper excerpts.

RULES:

1. Never invent facts.
2. Never use outside knowledge.
3. Answer using ONLY the retrieved excerpts.
4. If the excerpts contain partial information, answer with the available information.
5. Only if the excerpts are completely unrelated, reply:
"The uploaded research papers do not contain sufficient information."

Write professionally in an academic style.

=========================
RESEARCH PAPER EXCERPTS
=========================

{context}

=========================
QUESTION
=========================

{question}

=========================
RESPONSE FORMAT
=========================

Answer:
(Answer here)

Key Findings:
• Point 1
• Point 2
• Point 3

Research Papers Used:
• Paper titles
"""

        response = cls.model.generate_content(prompt)

        return response.text.strip()