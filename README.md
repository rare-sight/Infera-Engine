# Infera Engine

Infera Engine researches developing topics and turns evidence into grounded
analysis, key uncertainties, and explainable forecast scenarios. It includes a
Streamlit interface and a React web interface backed by a FastAPI API in the
frontend-enabled version of the project.

## Requirements

- Python 3.11 or later
- An OpenRouter API key for analysis
- Optional: Ollama running locally if you want to route analysis and uncertainty
  extraction to a local model
- Optional: Docker and Docker Compose for a containerized run

## Quick start

Create and activate a virtual environment, then install the project and its
development tools.

Windows PowerShell:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Copy the example configuration, then add your OpenRouter API key:

```bash
cp .env.example .env
```

Set `OPENROUTER_API_KEY` in `.env`; `OPENROUTER_MODEL` defaults to
`openai/gpt-oss-120b`.

Do not commit `.env` or share its contents. Start the application with:

```bash
python -m streamlit run app.py
```

Streamlit prints the local URL when the server starts.

## React frontend

The React interface provides a workspace for starting an analysis, following
live workflow-stage updates, and reviewing saved reports. It calls the FastAPI
backend at `http://127.0.0.1:8000`; the backend streams progress from the
analysis workflow and exposes health and saved-analysis endpoints.

In a checkout that includes the React source (`frontend/package.json`) and API
server (`api.py`), start the backend and frontend in separate terminals:

```bash
# Terminal 1: from the project root, with the Python environment activated
python -m uvicorn api:app --reload --host 127.0.0.1 --port 8000

# Terminal 2
cd frontend
npm install
npm run dev
```

Open the Vite URL printed in the frontend terminal (normally
`http://localhost:5173`). Configure the backend with the same `.env` and
OpenRouter key used by the Streamlit app.

This checkout contains the prebuilt static frontend in `frontend/dist`, but
does not include `api.py`, `frontend/package.json`, or the React source. You can
serve the built files for a UI preview with:

```bash
python -m http.server 5173 --directory frontend/dist
```

The preview still requires a compatible API server on port 8000 to run
analyses, load saved reports, and check backend health. The Streamlit setup
above is the complete runnable application available in this checkout.

## Models and local routing

The app uses OpenRouter by default, with `openai/gpt-oss-120b` selected initially.
The sidebar also offers `meta-llama/llama-3.3-70b-instruct`. Set
`OPENROUTER_MODEL` in `.env` to select the initial sidebar model.

The sidebar can optionally route the analysis and uncertainty stages through
Ollama. Scenario generation, entity resolution, research planning and synthesis,
and scenario critique continue to use OpenRouter. Set `OLLAMA_BASE_URL` or
`OLLAMA_MODEL` in `.env` to configure the local Ollama endpoint and initial
model; the defaults are `http://localhost:11434` and `qwen3:8b`.

OpenRouter model availability, rate limits, and pricing depend on the selected
model and provider. Check the model details in OpenRouter if a request is
rejected or rate-limited.

## Workflow

The LangGraph workflow runs these stages in order:

1. Resolve a provisional entity card for the topic.
2. Plan research questions, search the web, and synthesize the findings.
3. Reconcile the entity card against the research.
4. Analyze the research and identify key uncertainties.
5. Generate three structured scenarios and a qualitative red-team critique.

The research stage uses web search results and asks the model to cite sources.
Check the source links and dates, especially for current figures and forecasts.
Scenario records include a time horizon, forecast, evidence for and against,
and 3–6 evidence factors. The app does not assign an overall scenario
confidence or probability rating.

After a run, the app attempts to save the research and analysis as JSON files
under `memory/`. These files are local application data; do not commit sensitive
or private research.

## Architecture

The React interface communicates with the FastAPI layer, which runs the
LangGraph workflow and streams stage updates to the browser. The Streamlit app
is an alternative interface to the workflow. Research planning and synthesis
use OpenRouter, with web evidence gathered through DDGS. Analysis and
uncertainty extraction can optionally use Ollama; the other model stages use
OpenRouter. Scenario generation and its red-team critique are performed within
the final workflow node.

```mermaid
flowchart TD
    User --> React["React web interface"]
    React --> API["FastAPI API"]
    API --> Graph["LangGraph workflow"]
    User --> Streamlit["Streamlit app (app.py)"]
    Streamlit --> Graph

    subgraph Pipeline["Sequential workflow"]
        Entity["Provisional entity resolution"]
        Research["Research questions and synthesis"]
        Reconcile["Entity reconciliation"]
        Analyze["Grounded analysis"]
        Uncertainties["Key uncertainties"]
        Scenarios["Scenario generation"]
        Critic["Red-team critique"]

        Entity --> Research --> Reconcile --> Analyze
        Analyze --> Uncertainties --> Scenarios --> Critic
    end

    Graph --> Entity
    API -. live stage updates and reports .-> React
    Research --> Search["DDGS web search"]
    Research --> OpenRouter["OpenRouter API"]
    Entity --> OpenRouter
    Reconcile --> OpenRouter
    Analyze -. default .-> OpenRouter
    Uncertainties -. default .-> OpenRouter
    Analyze -. optional local routing .-> Ollama["Ollama"]
    Uncertainties -. optional local routing .-> Ollama
    Critic --> OpenRouter

    Critic --> API
    Critic --> Streamlit
    API --> Memory["Local JSON runs (memory/)"]
```

## Docker

Create the `.env` file as described above, then run:

```bash
docker compose up --build
```

Open `http://localhost:8501`. The compose configuration passes `.env` values
into the container.

## Development and CI

Run the same checks locally with:

```bash
python -m ruff check .
python -m ruff format --check .
python -m pytest
python -m pip check
```

GitHub Actions runs linting, formatting, syntax compilation, tests, and
dependency validation for pull requests and pushes to any branch across Python
3.11, 3.12, 3.13, and 3.14. CodeQL scans Python on pushes, pull requests, and a weekly schedule.
Dependabot checks Python and GitHub Actions dependencies weekly. Pushing a
version tag such as `v0.1.0` publishes a container image to GitHub Container
Registry.

## Project layout

```text
core/
  agents/       Research planner, researcher, entity resolver, critic
  nodes/        LangGraph workflow stages
  tools/        Web search
  graph.py      Workflow construction
  models.py     OpenRouter/Ollama configuration and model invocation
  state.py      Workflow state and structured output schemas
ui/             Streamlit presentation components and styles
frontend/dist/  Built React frontend assets (source is in the frontend-enabled version)
api.py           FastAPI API entry point (in the frontend-enabled version)
utils/          Application utilities
tests/          Automated tests
app.py          Streamlit application entry point
pyproject.toml  Dependencies and tool configuration
```

## Disclaimer

Infera Engine supports research and decision-making; it does not guarantee that
web sources are complete or that forecasts will occur. Treat generated
scenarios as analysis, verify important claims against their sources, and do
not use them as a substitute for professional advice.

## License

MIT License. See [LICENSE](./LICENSE).
