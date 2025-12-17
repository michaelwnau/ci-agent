# Agent Development Guide

This document provides an overview of the `ci-agent` repository and guidelines for development. It is intended to help AI agents and developers understand the codebase, setup the environment, and follow project standards.

## Project Overview

**ci-agent** is a Competitive Intelligence Agent application.
*   **Core Function**: Performs CI tasks using a meta-language and generative AI.
*   **AI Provider**: **Google Generative AI (Gemini)** is the preferred runtime. OpenAI integration exists but is deprecated/legacy.
*   **Interface**: Streamlit UI and Command Line Interface (CLI).
*   **Language**: Python 3.11+.

## Architecture & Structure

The project follows a standard Python `src`-layout:

*   `src/ci_agent/`: Main package source code.
    *   `agent.py`: Core agent logic and AI integration.
    *   `cli.py`: Command-line entry point.
    *   `streamlit_app.py`: Streamlit UI entry point.
*   `tests/`: Pytest test suite.
*   `Makefile`: Automation for common tasks (setup, lint, test, run).
*   `pyproject.toml`: Project configuration and dependencies.
*   `uv.lock`: Locked dependencies (managed by `uv`).
*   `.github/workflows/`: CI/CD pipelines.

## Development Environment

This project uses **`uv`** for fast, reproducible dependency management.

### Setup
To set up the environment locally:
```bash
make setup
```
This command creates a virtual environment in `.venv` and syncs dependencies.

### Running the App
To run the Streamlit UI:
```bash
make run
```
The app will be available at `http://localhost:8501`.

### CLI Usage
To run the CLI:
```bash
python -m ci_agent.cli --help
```

## Coding Standards & Guidelines

### Dependency Management
*   **Strictly use `uv`**. Do not use `pip` directly unless necessary for specific overrides.
*   Dependencies are defined in `pyproject.toml`.
*   Always commit `uv.lock` to ensure reproducibility.

### Linting & Formatting
*   **Tool**: `ruff` is used for both linting and formatting.
*   **Configuration**: See `.ruff.toml` and `pyproject.toml`.
*   **Command**:
    ```bash
    make lint
    ```
    Always run this before committing changes.

### AI Integration
*   **Preferred**: Use `google-generativeai` SDK.
*   **Legacy**: Avoid adding new dependencies on OpenAI unless strictly necessary for backward compatibility.
*   **Keys**: Never commit API keys. Use `.env` file (loaded via `python-dotenv`).

### Testing
*   **Tool**: `pytest`.
*   **Command**:
    ```bash
    make test
    ```
*   Ensure all new features have corresponding test coverage.

## CI/CD
*   GitHub Actions (`.github/workflows/ci.yml`) run on every push.
*   The pipeline runs `lint`, `test`, and builds the Docker image.

## Agent Instructions
When modifying this codebase:
1.  **Respect the `Makefile`**: Use provided targets (`make setup`, `make lint`, `make test`) instead of running raw commands when possible.
2.  **Check `uv.lock`**: If you modify `pyproject.toml`, remember that `uv sync` or `make setup` will update the lockfile.
3.  **Prioritize Gemini**: If implementing new AI features, default to Google's Generative AI.
