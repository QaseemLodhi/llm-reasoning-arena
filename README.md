# LLM Reasoning Arena

Compare how well different LLMs solve reasoning puzzles — side by side, with live streaming.

The app uses a Gradio UI to run **Gemini** and **Groq** models on preset puzzles or your own custom questions.

## Features

- **Single Model** tab — pick Gemini or Groq and stream the answer live
- **Compare Models** tab — run both models in parallel, side by side
- Preset reasoning puzzles or custom questions
- Auto-scoring against known answers for preset puzzles
- Loading indicators while results stream in

## Prerequisites

- Python 3.10+ (tested with 3.14)
- A free Google AI (Gemini) API key
- A free Groq API key

## Setup

### 1. Clone and enter the project

```bash
cd llm-reasoning-arena
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate   # macOS / Linux
# .venv\Scripts\activate    # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Add your API keys

Copy the example env file and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env`:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
```

### 5. Run the app

```bash
python app.py
```

Open the local URL shown in the terminal (usually [http://127.0.0.1:7860](http://127.0.0.1:7860)).

## How to create free API keys

### Google Gemini (Google AI Studio)

1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Sign in with a Google account
3. Open **Get API key** (or [https://aistudio.google.com/apikey](https://aistudio.google.com/apikey))
4. Click **Create API key**
5. Create a key in a new or existing Google Cloud project
6. Copy the key into `.env` as `GOOGLE_API_KEY`

**Notes**

- Free tier has rate limits (requests per minute / day). If you hit `429 RateLimitError`, wait and retry, or switch the model in `config.py`.
- Default Gemini model in this project: `gemini-3.1-flash-lite-preview` (set in `config.py`).

### Groq

1. Go to [Groq Console](https://console.groq.com/)
2. Sign up or log in
3. Open **API Keys**
4. Click **Create API Key**, give it a name, and create it
5. Copy the key into `.env` as `GROQ_API_KEY`

**Notes**

- Groq free tier is generous for learning and demos, but still rate-limited.
- Default Groq model in this project: `openai/gpt-oss-120b` (set in `config.py`).

## Project structure

```text
llm-reasoning-arena/
├── app.py              # Gradio UI (tabs, streaming, toggle inputs)
├── arena.py            # Ask / stream models, scoring, formatting
├── puzzles.py          # Preset puzzles + custom puzzle helpers
├── llm_clients.py      # OpenAI-compatible Gemini & Groq clients
├── config.py           # Env keys, model names, system prompt
├── test_client.py      # Quick smoke test for Gemini client
├── requirements.txt    # Python dependencies
├── .env.example        # Template for API keys
├── .env                # Your secrets (gitignored)
└── README.md
```

## Code structure diagram

```mermaid
flowchart TB
    subgraph UI["app.py — Gradio UI"]
        Single["Single Model tab"]
        Compare["Compare Models tab"]
        Toggle["Input mode toggle<br/>Preset puzzle ↔ Custom question"]
    end

    subgraph Core["arena.py — Arena logic"]
        Stream["stream_model()"]
        Ask["ask_model()"]
        Score["score_answer()"]
        Format["format_result()"]
        ClientPick["get_client_and_model()"]
    end

    subgraph Data["puzzles.py"]
        Presets["PUZZLES list"]
        Resolve["resolve_puzzle()"]
        Custom["make_custom_puzzle()"]
    end

    subgraph Clients["llm_clients.py"]
        GeminiClient["get_gemini_client()"]
        GroqClient["get_groq_client()"]
    end

    subgraph Config["config.py"]
        Env["GOOGLE_API_KEY / GROQ_API_KEY"]
        Models["GEMINI_MODEL / GROQ_MODEL"]
        System["SYSTEM_MESSAGE"]
    end

    subgraph APIs["External APIs"]
        GeminiAPI["Google Gemini<br/>OpenAI-compatible endpoint"]
        GroqAPI["Groq<br/>OpenAI-compatible endpoint"]
    end

    Single --> Resolve
    Compare --> Resolve
    Toggle --> Resolve
    Resolve --> Presets
    Resolve --> Custom

    Single --> ClientPick
    Compare --> ClientPick
    ClientPick --> GeminiClient
    ClientPick --> GroqClient

    Single --> Stream
    Compare --> Stream
    Stream --> Format
    Stream --> Score
    Ask --> Format

    GeminiClient --> Env
    GroqClient --> Env
    Stream --> Models
    Stream --> System
    Ask --> Models

    GeminiClient --> GeminiAPI
    GroqClient --> GroqAPI
```

### Request flow (simplified)

```mermaid
sequenceDiagram
    participant User
    participant App as app.py
    participant Arena as arena.py
    participant Client as llm_clients.py
    participant API as Gemini / Groq API

    User->>App: Click Run / Compare
    App->>App: resolve_puzzle (preset or custom)
    App->>Arena: stream_model(...)
    Arena->>Client: get_gemini_client / get_groq_client
    Client->>API: chat.completions.create(stream=True)
    loop Streaming chunks
        API-->>Arena: delta.content / delta.reasoning
        Arena-->>App: partial formatted answer
        App-->>User: Live UI update
    end
    App-->>User: Final answer (+ score for preset puzzles)
```

## File responsibilities

| File | Role |
|------|------|
| `app.py` | Gradio UI, button loaders, parallel compare streaming |
| `arena.py` | Model calls, streaming, scoring, error formatting |
| `puzzles.py` | Puzzle data and preset/custom resolution |
| `llm_clients.py` | Thin wrappers around the OpenAI SDK for Gemini & Groq |
| `config.py` | Keys, endpoints, model IDs, system prompt |
| `test_client.py` | Quick Gemini connectivity check |

## Changing models

Edit `config.py`:

```python
GEMINI_MODEL = "gemini-3.1-flash-lite-preview"
GROQ_MODEL = "openai/gpt-oss-120b"
```

If a model is rate-limited or unavailable, swap to another model your free key supports (for example another Gemini Flash variant, or a different Groq model from the [Groq model list](https://console.groq.com/docs/models)).

## Troubleshooting

| Issue | What to try |
|-------|-------------|
| `429 RateLimitError` | Free-tier quota hit. Wait, switch models in `config.py`, or check [Gemini rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) |
| Missing API key errors | Ensure `.env` exists and keys are set; restart the app after editing |
| Gradio Blocks / click errors | Make sure all UI components stay inside `with gr.Blocks():` |
| Empty / short Gemini answers | Reasoning models differ; Groq may put detail in `reasoning`, Gemini in `content` |

## License

For learning and personal use. Add a license file if you plan to publish the project.
