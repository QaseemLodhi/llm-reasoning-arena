from llm_clients import get_gemini_client

from config import GEMINI_MODEL, SYSTEM_MESSAGE

client =  get_gemini_client()

response = client.chat.completions.create(
    model=GEMINI_MODEL, 
    messages=[
    {"role": "system", "content": SYSTEM_MESSAGE},
    {"role": "user", "content": "What is 2 + 4"},
    ],
)

print(response.choices[0].message.content)