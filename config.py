import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY= os.getenv('GOOGLE_API_KEY')
GROQ_API_KEY= os.getenv('GROQ_API_KEY')

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"
GROQ_URL = "https://api.groq.com/openai/v1"

GEMINI = "Gemini"
GROQ = "Groq"

GEMINI_MODEL = "gemini-3.1-flash-lite-preview"
GROQ_MODEL = "openai/gpt-oss-120b"

SYSTEM_MESSAGE = (
    "You are a reasoning assistant that responds in markdown with code blocks. "
    "Think carefully, analyze deeply, and never work on assumptions. "
    "Always show your full step-by-step reasoning before the final answer, "
    "even when the question asks for a short or single-value response."
)

