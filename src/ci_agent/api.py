import importlib
import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from ci_agent.call_builder import build_call

load_dotenv()

app = FastAPI(title="CI Agent API")


class AgentRequest(BaseModel):
    command: str
    entities: list[str] | None = None
    entity: str | None = None
    criteria: list[str] | None = None
    topic: str | None = None
    urls: list[str] | None = None
    format: str = "markdown"
    tone: str = "analyst"
    length_hint: str = "standard"
    assumptions_ok: bool = True


class AgentResponse(BaseModel):
    output: str


@app.post("/api/run", response_model=AgentResponse)
async def run_agent(request: AgentRequest):
    try:
        # Build the prompt using the existing helper
        user_input = build_call(
            cmd=request.command,
            entities=request.entities,
            entity=request.entity,
            criteria=request.criteria,
            topic=request.topic,
            urls=request.urls,
            fmt=request.format,
            length_hint=request.length_hint,
            tone=request.tone,
            assumptions_ok=request.assumptions_ok,
        )

        # Determine backend (Google vs OpenAI)
        google_api_key = os.getenv("GOOGLE_API_KEY")
        use_google = bool(google_api_key)

        if use_google:
            from ci_agent.google_adapter import generate_from_prompt

            # generate_from_prompt is likely sync, so we run it directly or in a threadpool if needed.
            # For now, assuming it's fast enough or we accept blocking.
            # If it's truly blocking and slow, we should use run_in_executor.
            output = generate_from_prompt(user_input)
            return AgentResponse(output=output)
        else:
            # OpenAI Path
            # Import lazily to avoid overhead if not used
            agents = importlib.import_module("agents")
            agent_module = importlib.import_module("ci_agent.agent")
            Runner = agents.Runner

            # Run the agent
            # Runner.run is async
            result = await Runner.run(agent_module.ci_agent, user_input)
            return AgentResponse(output=result.final_output)

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@app.get("/api/health")
def health_check():
    return {"status": "ok"}
