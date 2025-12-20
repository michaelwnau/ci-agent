# Competitive Intelligence in the Terminal

```
 ██████╗██╗   ██╗████████╗ ██████╗ ██╗   ██╗████████╗
██╔════╝██║   ██║╚══██╔══╝██╔═══██╗██║   ██║╚══██╔══╝
██║     ██║   ██║   ██║   ██║   ██║██║   ██║   ██║   
██║     ██║   ██║   ██║   ██║   ██║██║   ██║   ██║   
╚██████╗╚██████╔╝   ██║   ╚██████╔╝╚██████╔╝   ██║   
 ╚═════╝ ╚═════╝    ╚═╝    ╚═════╝  ╚═════╝    ╚═╝   
```

Competitive Intelligence Agent built around a meta-language for CI tasks, featuring a high-fidelity **Textual TUI**, simple Markdown for exportable reports, and deterministic dependency management with `uv`.

## Primary Interface: Textual TUI

The **Textual TUI** (`cutout-cli`) is the primary way to interact with the CI Agent. It provides a rich, dashboard-like experience in your terminal:
- **Interactive Configuration**: Real-time validation and dynamic field visibility based on the selected CI command.
- **Side-by-Side Views**: View generated prompts, raw LLM outputs, and the final "Report" tab simultaneously.
- **Report Lab**: Accumulate outputs from multiple different commands (e.g., a landscape followed by a SWOT) into a unified report before exporting.
- **Gruvbox Theming**: A deep, focused color palette designed for analysts spenting long sessions in the terminal.

## Model Context Protocol (MCP)

The **MCP Server** (`cutout-mcp`) enables you to call CUTOUT agents directly from other applications like **Claude Desktop**, **Cursor**, **Obsidian**, or **Notion**. This allows you to generate competitive intelligence without leaving your primary research or writing environment.

### Available Tools

- `generate_landscape`: Multi-entity market landscape analysis.
- `compare_entities`: Head-to-head tactical comparison of two companies.
- `generate_matrix`: Evaluate multiple entities across specific criteria.
- `analyze_signals`: Scan for weak signals and emerging trends on a topic.
- `generate_playbook`: Actionable tactics for winning against a specific competitor.
- `generate_price_band`: Deep dive into competitor pricing and market positioning.

### Setup and Usage

1. **Install Dependencies**: Ensure you have the `mcp` libraries installed.
   ```bash
   uv pip install -e .
   ```

2. **Configure Client**: Add the following to your MCP client configuration (e.g., `claude_desktop_config.json`):
   ```json
   {
     "mcpServers": {
       "cutout": {
         "command": "uv",
         "args": ["--project", "/path/to/ci-agent", "run", "cutout-mcp"],
         "env": {
           "GOOGLE_API_KEY": "your_api_key_here"
         }
       }
     }
   }
   ```

3. **Required Environment**: The server requires `GOOGLE_API_KEY` to be set in the environment or passed via the config.

## Agent Architecture & Implementations

### 1. Core CI Agent (`src/ci_agent`)
The primary implementation uses a traditional prompt engineering approach based on a custom **Meta-Language**.
- **User Interface**: Comprehensive **Textual TUI** (`cutout-cli`) is the **primary user interface**, providing a rich, interactive exploration experience.
- **Prompting**: Uses structured templates (`prompt.py`) with deep scoring rubrics and source hierarchies.
- **Maturity**: Stable and ready for production use.
- **Output**: Generates high-quality Markdown reports and supports JSON export.

### 2. DSPy CI Agent (`ci-agent-dspy`) — *Experimental / Under Development*
A newer, high-precision implementation built on the **DSPy** framework.
- **Framework**: Replaces traditional raw prompts with **Signatures** (type-safe interfaces for LLM tasks).
- **Reasoning**: Natively leverages **Chain-of-Thought (CoT)** for every analysis step, improving transparency and accuracy.
- **Optimization**: Uses programmatic logic to enforce source hierarchies and rubrics, reducing the stochastic nature of LLM outputs.
- **Status**: Under active development; ideal for research and highly complex multi-step reasoning tasks.

---

## Technology Stack

### Google Gen AI SDK (ADK) Advantages
We have migrated the entire project to the latest **Google Gen AI SDK (`google-genai`)** for several critical advantages:
- **Strict Type-Safety**: Utilizes internal type definitions (`types.GenerateContentConfig`) for rigid control over generation parameters.
- **Native Gemini Support**: Optimized specifically for **Gemini 2.0 Flash** and **1.5 Pro**, ensuring faster response times and better reasoning performance.
- **Agent-First Design**: The SDK is built for modern agentic workflows, providing better support for structured inputs/outputs.

### DSPy: Tradeoffs & Benefits
The inclusion of DSPy offers a sophisticated alternative to raw prompting:
- **Benefits**:
    - **Reduced Stochasticity**: By defining tasks as signatures, we reduce "prompt drift" and ensure consistent outputs.
    - **Modularity**: Logic, rubrics, and source hierarchies are isolated into components, preventing context bleeding.
    - **Inspectable Reasoning**: Chain-of-Thought is mandatory, providing an audit trail for the agent's logic.
- **Tradeoffs**:
    - Slightly higher latency due to the explicit reasoning (CoT) steps.
    - Higher abstraction level compared to standard string templates.

### Core Ecosystem
- **uv**: Fast, reproducible dependency resolution and virtual environments.
- **ruff**: Blazing fast lint and format checks in local and CI workflows.
- **Textual**: Modern TUI framework for a rich terminal experience.
- **Podman/Docker**: Multi-stage builds for secure, non-root deployments.

## Repository Structure

```
ci-agent/
  pyproject.toml
  uv.lock                 # optional; generated by uv and committed for deterministic builds
  .ruff.toml
  .dockerignore
  Dockerfile
  Makefile
  README.md
  src/
    ci_agent/
      __init__.py
      cli.py
      cutout_cli.py
      google_adapter.py
      prompt.py
      tui.py
      tui.css
  tests/
    test_ci_agent.py
    test_tui.py
  .github/
    workflows/
      ci.yml
```

## Prerequisites

- Python 3.11 or later
- `uv` installed locally (we use `uv` to manage the project virtualenv and dependencies)
- Podman (recommended for local container runs) or Docker (used by CI)
- A Google Generative (Gemini) API key to enable the preferred runtime path. Add it locally to a `.env` file as `GOOGLE_API_KEY=your_key_here` and do NOT commit that file into the repo. If you have an ADK/enterprise setup, follow your org's auth guidance.

Important: This repository manages all project dependencies with `uv`. Prefer `uv` commands or the provided `make` targets so the `uv.lock` file remains authoritative and builds are reproducible. Avoid direct `pip install` for project dependencies unless explicitly instructed.

## Quickstart (Local)

1. Create environment and sync dependencies.

Environment note: the app reads `GOOGLE_API_KEY` from a local `.env` (via `python-dotenv`) if present. Do not commit your `.env` file or your API keys to source control.

Recommended (creates `.venv` and syncs deps via `uv`):

```bash
make setup
```

To ensure all necessary CLI and TUI dependencies are installed:

```bash
pip install -e '.[dev]'
```

2. Lint and test.

```bash
make lint
make test
```

3. Run the TUI.

```bash
cutout-cli
```

## Command-line Usage

The CLI wraps the agent and builds a meta-language call based on arguments.

To start the Textual TUI:

```bash
cutout-cli
```

To run a command directly via the CLI:

```bash
python -m ci_agent.cli --cmd CI_landscape --entities "Company A" "Company B" "Company C" --format markdown --urls https://example1.com https://example2.com https://example3.com
```

Adding URLs with the `--urls` flag provides specific sources for the agent to research, significantly improving the accuracy and factual basis of the analysis. The agent will primarily use information from these sources.

Examples for the direct CLI (not TUI):

```bash
python -m ci_agent.cli --cmd CI_compare --entities "Company A" "Company B" --format markdown --urls https://example1.com https://example2.com
python -m ci_agent.cli --cmd CI_matrix --entities "Company A" "Company B" "Company C" --criteria "Evaluation speed" "ATO readiness" "Integration effort" "TCO 3yr"
python -m ci_agent.cli --cmd CI_signals --topic "AI-enabled knowledge management in U.S. federal market"
python -m ci_agent.cli --cmd CI_playbook --entity "Company A" --urls https://example1.com
```

## Docker

Build the image:

```bash
make docker-build
```

Run the container (preferred: configure `GOOGLE_API_KEY` in your environment or `.env`):

```bash
# Unix/macOS
export GOOGLE_API_KEY=YOUR_GOOGLE_KEY
docker run -it ci-agent:latest
# 

# Windows PowerShell
$env:GOOGLE_API_KEY = 'YOUR_GOOGLE_KEY'
docker run -it ci-agent:latest
```

Note: The repository previously recommended `OPENAI_API_KEY` in some examples; that usage is deprecated. If you need to exercise legacy OpenAI paths, set `OPENAI_API_KEY`, but prefer `GOOGLE_API_KEY` for current development.

## DSPy Implementation (Experimental)

A high-precision implementation using **DSPy** and the new **Google Gen AI SDK** (`google-genai`) is available in the `ci-agent-dspy/` directory. This version focuses on structured reasoning and programmatic prompt optimization.

### Setup and Usage

1. **Navigate and set up environment**:
   ```bash
   cd ci-agent-dspy
   uv sync
   ```

2. **Configure API Key**:
   Create a `.env` file in the `ci-agent-dspy/` directory:
   ```env
   GEMINI_API_KEY=your_key_here
   ```

3. **Run the DSPy Agent**:
   ```bash
   # Run a decision matrix
   uv run main.py --task matrix --target "Google, OpenAI, Meta"
   
   # Run a market landscape
   uv run main.py --task landscape --target "Acme, Beta, Gamma"
   
   # Run a SWOT analysis
   uv run main.py --task swot --target "Acme Corp"
   ```

## Local container (Podman preferred)

For local development we recommend using Podman where available. The repository provides both Podman-specific make targets and generic `container-*` targets which prefer Podman on Unix-like systems and fall back to Docker if Podman isn't installed.

Build (preferred: podman):

```bash
# prefer Podman when available
make container-build
```

Or explicitly with Podman:

```bash
make podman-build
```

Run the container locally:

```bash
export GOOGLE_API_KEY=YOUR_KEY
make container-run
# or explicitly: make podman-run
```

Note: GitHub Actions CI in `.github/workflows/ci.yml` continues to use Docker buildx and the docker/* actions for image build/publish. The Makefile keeps `docker-build` and `docker-run` targets for CI and Docker users.

## GitHub Actions CI

The workflow `.github/workflows/ci.yml`:

1. Installs uv and syncs dependencies.
2. Runs ruff lint and format checks.
3. Runs pytest.
4. Builds and pushes a Docker image to GHCR for pushes to main or version tags (v*).

To enable GHCR pushes, ensure `packages: write` permission is available for the workflow and your repository is public or you have access rights.

## Runtime and provider guidance

This project now prefers Google Generative (Gemini) / ADK as the runtime for generation. Key points:

- Primary (recommended) runtime: `google-generativeai` / ADK (Gemini) — the Streamlit UI and adapters will try to use `GOOGLE_API_KEY` and ADK/GenerativeModel APIs when enabled.

If you're migrating from an OpenAI-based run, set `GOOGLE_API_KEY` and prefer the Google ADK workflows. The adapter will attempt to discover a supported Gemini model via the SDK and pick an appropriate model (for example, `gemini-1.5` family) when `GOOGLE_MODEL` is not set.

## Development Notes

- uv manages a local virtual environment at `.venv` when `UV_PROJECT_ENVIRONMENT=.venv` is set.
- ruff is configured via `.ruff.toml` or pyproject section. Use `make lint` to verify before commits.
- Commit `uv.lock` for reproducible CI builds.

## Pre-push Hooks

This project uses `pre-commit` hooks to enforce quality standards before pushing.
The hooks automatically run:
1. `ruff check --fix`
2. `ruff format`
3. `pytest`

To install the hooks manually:

```bash
uv run pre-commit install --hook-type pre-push
```

To run checks manually:

```bash
uv run pre-commit run --hook-stage push --all-files
```

## Troubleshooting

- If `uv sync` fails inside Docker due to network constraints, ensure your environment has access to PyPI or the package index used by `uv`.
- If you see errors about missing `google.generativeai`, install the optional Google SDK into the uv-managed environment:

  ```bash
  UV_PROJECT_ENVIRONMENT=.venv uv pip install google-generativeai
  ```

- If the adapter prints a model-not-found or 404 error, the SDK may be talking to an API version that no longer exposes older models (for example `gemini-1.0`). Set `GOOGLE_MODEL` to a supported model name or allow the adapter to discover a supported model via `list_models()`.

- For JSON output, ensure the requested `format` is `json` and that the model instructions return valid JSON.

## License

Copyright (c) 2025 Michael Nau
