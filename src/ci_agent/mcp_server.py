from typing import Annotated

from mcp.server.fastmcp import FastMCP

from ci_agent.call_builder import build_call
from ci_agent.google_adapter import generate_from_prompt

# Initialize FastMCP server
mcp = FastMCP("CUTOUT Competitive Intelligence")


@mcp.tool()
async def generate_landscape(
    entities: Annotated[list[str], "List of companies or entities to research"],
    urls: Annotated[list[str] | None, "Up to 3 optional research URLs"] = None,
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
    text, _ = generate_from_prompt(prompt)
    return text


@mcp.tool()
async def compare_entities(
    entities: Annotated[list[str], "Two entities to compare (e.g., ['Company A', 'Company B'])"],
    urls: Annotated[list[str] | None, "Up to 3 optional research URLs"] = None,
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
    text, _ = generate_from_prompt(prompt)
    return text


@mcp.tool()
async def generate_matrix(
    entities: Annotated[list[str], "List of entities for the matrix"],
    criteria: Annotated[list[str], "Criteria to evaluate against (e.g., ['Price', 'UX'])"],
    urls: Annotated[list[str] | None, "Up to 3 optional research URLs"] = None,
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
    text, _ = generate_from_prompt(prompt)
    return text


@mcp.tool()
async def analyze_signals(
    topic: Annotated[str, "The strategic topic to scan for signals"],
    urls: Annotated[list[str] | None, "Up to 3 optional research URLs"] = None,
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
    text, _ = generate_from_prompt(prompt)
    return text


@mcp.tool()
async def generate_playbook(
    entity: Annotated[str, "The target entity for the playbook"],
    urls: Annotated[list[str] | None, "Up to 3 optional research URLs"] = None,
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
    text, _ = generate_from_prompt(prompt)
    return text


@mcp.tool()
async def generate_price_band(
    entity: Annotated[str, "The entity to analyze pricing for"],
    urls: Annotated[list[str] | None, "Up to 3 optional research URLs"] = None,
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
    text, _ = generate_from_prompt(prompt)
    return text


@mcp.tool()
async def generate_patent_report(
    entity: Annotated[str, "The entity to search patents for"],
    tone: Annotated[str, "Tone of the report"] = "analyst",
) -> str:
    """
    Search for and summarize patents for a specific entity.
    """
    from ci_agent.patent_search_mcp import search_patents

    patent_data = await search_patents(entity)
    prompt = build_call(
        "CI_patent",
        entity=entity,
        tone=tone,
    )
    enriched_prompt = (
        f"<patent_search_results>\n{patent_data}\n</patent_search_results>\n\n" + prompt
    )
    text, _ = generate_from_prompt(enriched_prompt)
    return text


@mcp.tool()
async def generate_partner_report(
    entities: Annotated[list[str], "Two entities to analyze for partnership"],
    urls: Annotated[list[str] | None, "Up to 3 optional research URLs"] = None,
    tone: Annotated[str, "Tone of the report"] = "analyst",
) -> str:
    """
    Generate a strategic partnering report between two entities.
    """
    prompt = build_call(
        "CI_partner",
        entities=entities,
        urls=urls[:3] if urls else None,
        tone=tone,
    )
    text, _ = generate_from_prompt(prompt)
    return text


@mcp.tool()
async def search_federal_spending(
    entity: Annotated[str, "The entity to search USASpending for"],
) -> str:
    """
    Search USASpending.gov for federal contract awards and spending summary for a specific entity.
    """
    from ci_agent.usaspending_mcp import search_usaspending

    return await search_usaspending(entity)


@mcp.tool()
async def generate_master_report(
    entity: Annotated[str, "The entity to generate a comprehensive report for"],
    tone: Annotated[str, "Tone of the report"] = "analyst",
) -> str:
    """
    Generate a comprehensive master report integrating all competitive intelligence queries (Patents, Spending, SWOT, Playbook).
    """
    import asyncio

    from ci_agent.patent_search_mcp import search_patents
    from ci_agent.usaspending_mcp import search_usaspending

    # Run both searches in parallel
    patent_data, spending_data = await asyncio.gather(
        search_patents(entity),
        search_usaspending(entity),
    )

    prompt = build_call(
        "CI_all",
        entity=entity,
        tone=tone,
    )
    enriched_prompt = (
        f"<patent_search_results>\n{patent_data}\n</patent_search_results>\n"
        f"<spending_search_results>\n{spending_data}\n</spending_search_results>\n\n"
        + prompt
    )
    text, _ = generate_from_prompt(enriched_prompt)
    return text


def main():
    """Entry point for the MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()
