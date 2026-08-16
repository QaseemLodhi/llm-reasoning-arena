from concurrent.futures import ThreadPoolExecutor

from openai import APIError, RateLimitError

from config import GEMINI, GEMINI_MODEL, GROQ, GROQ_MODEL, SYSTEM_MESSAGE
from llm_clients import get_gemini_client, get_groq_client
from puzzles import get_puzzle_by_id


def format_api_error(model_name, error):
    if isinstance(error, RateLimitError):
        return (
            f"**Error:** API rate limit reached for **{model_name}**.\n\n"
            "The free tier has a daily request limit. Wait a few minutes and try again, "
            "or check your quota at https://ai.google.dev/gemini-api/docs/rate-limits"
        )
    if isinstance(error, APIError):
        return f"**Error:** {model_name} API error ({error.status_code}): {error.message}"
    return f"**Error:** {model_name} failed: {error}"


def combine_model_output(content, reasoning=""):
    parts = []
    if reasoning and reasoning.strip():
        parts.append(f"**Reasoning:**\n\n{reasoning.strip()}")
    if content and content.strip():
        parts.append(f"**Answer:**\n\n{content.strip()}")
    return "\n\n".join(parts)


def ask_model(client, mode_name, system_message, prompt_question):
    try:
        response = client.chat.completions.create(
            model=mode_name,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt_question}    
            ]
        )
    except (RateLimitError, APIError) as error:
        return format_api_error(mode_name, error)

    message = response.choices[0].message
    reasoning = getattr(message, "reasoning", None) or ""
    content = message.content or ""
    return combine_model_output(content, reasoning)


def stream_model(client, model_name, system_message, prompt):
    try:
        stream = client.chat.completions.create(
            model=model_name,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt},
            ],
            stream=True,
        )
    except (RateLimitError, APIError) as error:
        yield format_api_error(model_name, error)
        return

    reasoning = ""
    content = ""
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta
            if getattr(delta, "reasoning", None):
                reasoning += delta.reasoning
            if getattr(delta, "content", None):
                content += delta.content
            yield combine_model_output(content, reasoning)
    except (RateLimitError, APIError) as error:
        yield format_api_error(model_name, error)


def score_answer(model_answer, correct_answer):
    normalized = model_answer.lower().strip()
    correct = correct_answer.lower().strip()

    if correct in normalized:
        return "✅ Correct"
    return "❌ Wrong"


def format_result(model_choice, answer, puzzle, *, streaming=False):
    if answer.startswith("**Error:**"):
        return f"**Model:** {model_choice}\n\n{answer}"
    if streaming:
        return f"**Model:** {model_choice}\n\n{answer}"
    if not puzzle.get("correct_answer"):
        return f"**Model:** {model_choice}\n\n{answer}"
    score = score_answer(answer, puzzle["correct_answer"])
    return (
        f"**Model:** {model_choice}\n\n{answer}\n\n**Score:** {score}\n\n"
        f"**Correct answer:** {puzzle['correct_answer']}\n\n**Explanation:** {puzzle['explanation']}"
    )


def get_client_and_model(model_choice):
    if model_choice == GEMINI:
        return get_gemini_client(), GEMINI_MODEL
    if model_choice == GROQ:
        return get_groq_client(), GROQ_MODEL
    raise ValueError(f"Unknown model: {model_choice}")


def run_single(puzzle_id, model_choice):
    puzzle = get_puzzle_by_id(puzzle_id)
    client, model = get_client_and_model(model_choice)
    answer = ask_model(client, model, SYSTEM_MESSAGE, puzzle["question"])
    return format_result(model_choice, answer, puzzle)

def run_compare(puzzle_id):
    with ThreadPoolExecutor(max_workers=2) as executor:
        gemini_future = executor.submit(run_single, puzzle_id, GEMINI)
        groq_future = executor.submit(run_single, puzzle_id, GROQ)
        return gemini_future.result(), groq_future.result()


