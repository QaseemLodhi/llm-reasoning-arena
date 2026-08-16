import threading
from queue import Empty, Queue

import gradio as gr
from arena import format_api_error, format_result, get_client_and_model, stream_model
from config import GEMINI, GEMINI_MODEL, GROQ, GROQ_MODEL, SYSTEM_MESSAGE
from llm_clients import get_gemini_client, get_groq_client
from puzzles import PUZZLES, resolve_puzzle

puzzle_choices = [(p["title"], p["id"]) for p in PUZZLES]
CUSTOM_QUESTION = "Custom question"
MODEL_CHOICES = [GEMINI, GROQ]
COMPARE_LABEL = f"Compare {GEMINI} vs {GROQ}"


def toggle_input_mode(mode):
    use_custom = mode == CUSTOM_QUESTION
    return (
        gr.update(visible=not use_custom),
        gr.update(visible=use_custom),
    )


def run_single_with_loading(input_mode, puzzle_id, custom_question, model_choice):
    try:
        puzzle = resolve_puzzle(input_mode == CUSTOM_QUESTION, puzzle_id, custom_question)
    except ValueError as error:
        yield (
            gr.update(value="Run Arena", interactive=True),
            f"**Error:** {error}",
        )
        return

    yield (
        gr.update(value="Running...", interactive=False),
        "*Loading...*",
    )

    try:
        client, model = get_client_and_model(model_choice)
    except ValueError as error:
        yield (
            gr.update(value="Run Arena", interactive=True),
            f"**Error:** {error}",
        )
        return

    answer = ""
    for answer in stream_model(client, model, SYSTEM_MESSAGE, puzzle["question"]):
        yield (
            gr.update(value="Running...", interactive=False),
            format_result(model_choice, answer, puzzle, streaming=True),
        )

    yield (
        gr.update(value="Run Arena", interactive=True),
        format_result(model_choice, answer, puzzle),
    )


def compare_with_loading(input_mode, puzzle_id, custom_question):
    try:
        puzzle = resolve_puzzle(input_mode == CUSTOM_QUESTION, puzzle_id, custom_question)
    except ValueError as error:
        yield (
            gr.update(value=COMPARE_LABEL, interactive=True),
            f"**Error:** {error}",
            f"**Error:** {error}",
        )
        return

    yield (
        gr.update(value="Comparing...", interactive=False),
        "*Loading...*",
        "*Loading...*",
    )

    gemini_answer = [""]
    groq_answer = [""]
    updates = Queue()
    done = {"gemini": False, "groq": False}

    def run_gemini():
        try:
            for text in stream_model(
                get_gemini_client(), GEMINI_MODEL, SYSTEM_MESSAGE, puzzle["question"]
            ):
                gemini_answer[0] = text
                updates.put("gemini")
        except Exception as error:
            gemini_answer[0] = format_api_error(GEMINI, error)
            updates.put("gemini")
        finally:
            done["gemini"] = True
            updates.put("gemini_done")

    def run_groq():
        try:
            for text in stream_model(
                get_groq_client(), GROQ_MODEL, SYSTEM_MESSAGE, puzzle["question"]
            ):
                groq_answer[0] = text
                updates.put("groq")
        except Exception as error:
            groq_answer[0] = format_api_error(GROQ, error)
            updates.put("groq")
        finally:
            done["groq"] = True
            updates.put("groq_done")

    threading.Thread(target=run_gemini, daemon=True).start()
    threading.Thread(target=run_groq, daemon=True).start()

    while not (done["gemini"] and done["groq"]):
        try:
            updates.get(timeout=0.1)
        except Empty:
            continue
        yield (
            gr.update(value="Comparing...", interactive=False),
            format_result(GEMINI, gemini_answer[0], puzzle, streaming=True),
            format_result(GROQ, groq_answer[0], puzzle, streaming=True),
        )

    yield (
        gr.update(value=COMPARE_LABEL, interactive=True),
        format_result(GEMINI, gemini_answer[0], puzzle),
        format_result(GROQ, groq_answer[0], puzzle),
    )


with gr.Blocks(title="LLM Reasoning Arena") as demo:
    gr.Markdown("# LLM Reasoning Arena\nTest how well different LLMs solve reasoning puzzles.")

    with gr.Tab("Single Model"):
        input_mode = gr.Radio(
            ["Preset puzzle", CUSTOM_QUESTION],
            value="Preset puzzle",
            label="Input mode",
        )
        puzzle_dropdown = gr.Dropdown(
            choices=puzzle_choices,
            label="Select puzzle",
            value=PUZZLES[0]["id"],
        )
        custom_question = gr.Textbox(
            label="Custom question",
            placeholder="Enter your own reasoning puzzle...",
            lines=3,
            visible=False,
        )
        model_dropdown = gr.Dropdown(
            choices=MODEL_CHOICES,
            label="Select model",
            value=GEMINI,
        )
        run_btn = gr.Button("Run Arena", variant="primary")
        output = gr.Markdown()
        input_mode.change(
            toggle_input_mode,
            inputs=input_mode,
            outputs=[puzzle_dropdown, custom_question],
        )
        run_btn.click(
            run_single_with_loading,
            inputs=[input_mode, puzzle_dropdown, custom_question, model_dropdown],
            outputs=[run_btn, output],
            show_progress="full",
            show_progress_on=[run_btn, output],
        )

    with gr.Tab("Compare Models"):
        input_mode_2 = gr.Radio(
            ["Preset puzzle", CUSTOM_QUESTION],
            value="Preset puzzle",
            label="Input mode",
        )
        puzzle_dropdown_2 = gr.Dropdown(
            choices=puzzle_choices,
            label="Select puzzle",
            value=PUZZLES[0]["id"],
        )
        custom_question_2 = gr.Textbox(
            label="Custom question",
            placeholder="Enter your own reasoning puzzle...",
            lines=3,
            visible=False,
        )
        compare_btn = gr.Button(COMPARE_LABEL, variant="primary")
        with gr.Row():
            with gr.Column():
                gr.Markdown(f"### {GEMINI}")
                gemini_out = gr.Markdown()
            with gr.Column():
                gr.Markdown(f"### {GROQ}")
                groq_out = gr.Markdown()
        input_mode_2.change(
            toggle_input_mode,
            inputs=input_mode_2,
            outputs=[puzzle_dropdown_2, custom_question_2],
        )
        compare_btn.click(
            compare_with_loading,
            inputs=[input_mode_2, puzzle_dropdown_2, custom_question_2],
            outputs=[compare_btn, gemini_out, groq_out],
            show_progress="full",
            show_progress_on=[compare_btn, gemini_out, groq_out],
        )

if __name__ == "__main__":
    demo.launch()