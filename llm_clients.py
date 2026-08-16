from openai import OpenAI

from config import *

def get_gemini_client():
    return OpenAI(api_key=GOOGLE_API_KEY, base_url=GEMINI_URL)

def get_groq_client():
    return OpenAI(api_key=GROQ_API_KEY, base_url=GROQ_URL)