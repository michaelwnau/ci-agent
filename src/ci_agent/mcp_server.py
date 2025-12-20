import asyncio
import os
from typing import Annotated, Optional

import mcp.server.fastmcp as fastmcp
from mcp.server.fastmcp import FastMCP

from ci_agent.call_builder import build_call
from ci_agent.google_adapter import generate_from_prompt

# Initialize FastMCP server
mcp = FastMCP("CUTOUT Competitive Intelligence")


@mcp.tool()
async def generate_landscape(
    entities: Annotated[list[str], "List of companies or entities to research"],
    urls: Annotated[Optional[list[str]], "Up to 3 optional research URLs"] = None,
    tone: Annotated[str, "Tone of the report (e.g., analyst, executive)"] = "analyst",
) -> str:
    """
    Generate a high-level competitive landscape analysis for a group of entities.
    """
    prompt = build_call(
        "CI_landscape",
        entities=entities,
        urls=urls[:3] if urls else None,
        tone=tone,
    )
    return generate_from_prompt(prompt)


@mcp.tool()
async def compare_entities(
    entities: Annotated[list[str], "Two entities to compare (e.g., ['Company A', 'Company B'])"],
    urls: Annotated[Optional[list[str]], "Up to 3 optional research URLs"] = None,
    tone: Annotated[str, "Tone of the report"] = "analyst",
) -> str:
    """
    Perform a direct head-to-head comparison between two entities.
    """
    prompt = build_call(
        "CI_compare",
        entities=entities,
        urls=urls[:3] if urls else None,
        tone=tone,
    )
    return generate_from_prompt(prompt)


@mcp.tool()
async def generate_matrix(
    entities: Annotated[list[str], "List of entities for the matrix"],
    criteria: Annotated[list[str], "Criteria to evaluate against (e.g., ['Price', 'UX'])"],
    urls: Annotated[Optional[list[str]], "Up to 3 optional research URLs"] = None,
    tone: Annotated[str, "Tone of the report"] = "analyst",
) -> str:
    """
    Generate a tactical comparison matrix for multiple entities across specific criteria.
    """
    prompt = build_call(
        "CI_matrix",
        entities=entities,
        criteria=criteria,
        urls=urls[:3] if urls else None,
        tone=tone,
    )
    return generate_from_prompt(prompt)


@mcp.tool()
async def analyze_signals(
    topic: Annotated[str, "The strategic topic to scan for signals"],
    urls: Annotated[Optional[list[str]], "Up to 3 optional research URLs"] = None,
    tone: Annotated[str, "Tone of the report"] = "analyst",
) -> str:
    """
    Analyze weak signals and strategic trends for a specific topic.
    """
    prompt = build_call(
        "CI_signals",
        topic=topic,
        urls=urls[:3] if urls else None,
        tone=tone,
    )
    return generate_from_prompt(prompt)


@mcp.tool()
async def generate_playbook(
    entity: Annotated[str, "The target entity for the playbook"],
    urls: Annotated[Optional[list[str]], "Up to 3 optional research URLs"] = None,
    tone: Annotated[str, "Tone of the report"] = "analyst",
) -> str:
    """
    Generate a competitive playbook for winning against a specific entity.
    """
    prompt = build_call(
        "CI_playbook",
        entity=entity,
        urls=urls[:3] if urls else None,
        tone=tone,
    )
    return generate_from_prompt(prompt)


@mcp.tool()
async def generate_price_band(
    entity: Annotated[str, "The entity to analyze pricing for"],
    urls: Annotated[Optional[list[str]], "Up to 3 optional research URLs"] = None,
    tone: Annotated[str, "Tone of the report"] = "analyst",
) -> str:
    """
    Analyze the pricing strategy and market bands for an entity.
    """
    prompt = build_call(
        "CI_price_band",
        entity=entity,
        urls=urls[:3] if urls else None,
        tone=tone,
    )
    return generate_from_prompt(prompt)


def main():
    """Entry point for the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
