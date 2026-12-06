# Infera Engine

Infera researches developing topics, summarizes evidence, identifies uncertainty,
and compares plausible future scenarios.

> **Branch status:** `Tanishq_Varpe` currently contains the Streamlit interface.
> The React/Vite frontend and FastAPI backend described below are on `main` and
> have not been ported to this branch yet.

## React frontend

The React workspace provides:

- Topic search and a saved-brief library
- Live progress showing the active agent, its task, and completed/upcoming stages
- An analysis report organized into executive summary, entity profile, research,
  uncertainties, scenarios, and a visible red-team review
- OpenRouter-backed analysis through a FastAPI API

The analysis pipeline runs entity resolution, research planning and synthesis,
entity reconciliation, evidence analysis, uncertainty identification, and
scenario generation with a red-team review. Progress is streamed from the
backend, so the interface reports actual workflow stages.

### Run the React version

These instructions apply on the `main` branch, where the React and API source
files are present. Requirements: Python 3.11+, Node.js 20.19+ (or 22.12+), and
an OpenRouter API key.

```bash
git switch main
python -m pip install -r requirements.txt
```

Create `.env` in the project root and set:

```text
OPENROUTER_API_KEY=your_key_here
```

Start the backend in one terminal:

```bash
uvicorn api:app --reload
```

Start the frontend in another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the URL printed by Vite (normally `http://127.0.0.1:5173`). The API runs
on `http://127.0.0.1:8000`. Set `OPENROUTER_MODEL` in `.env` to select a
different model; the default is `openai/gpt-oss-120b`.

## Run the current `Tanishq_Varpe` branch

This branch's UI is Streamlit. Create and activate a virtual environment, then
install the project and development dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Copy `.env.example` to `.env`, then add your OpenRouter API key. Start the app:

```bash
python -m streamlit run app.py
```

Streamlit prints the local URL when it starts (normally
`http://localhost:8501`).

## Models and data

The React version routes every analysis stage through OpenRouter. The current
Streamlit version also supports optional local routing for the analysis and
uncertainty stages through Ollama. On that branch, configure `OLLAMA_BASE_URL`
or `OLLAMA_MODEL` in `.env` if needed; defaults are
`http://localhost:11434` and `qwen3:8b`.

Completed runs are saved as JSON under `memory/`. These are local application
data; review them before sharing or committing.

## Development

For the Streamlit branch, run the project checks with:

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest
python -m pip check
```

GitHub Actions runs linting, formatting, syntax compilation, tests, and
dependency validation across supported Python versions.

## License

MIT License. See [LICENSE](./LICENSE).
