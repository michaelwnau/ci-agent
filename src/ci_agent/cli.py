import argparse

from ci_agent.call_builder import build_call
from ci_agent.google_adapter import generate_from_prompt


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--cmd",
        required=True,
        choices=[
            "CI_section",
            "CI_summary",
            "CI_compare",
            "CI_landscape",
            "CI_matrix",
            "CI_signals",
            "CI_playbook",
            "CI_price_band",
            "CI_patent",
            "CI_partner",
            "CI_spending",
            "CI_all",
        ],
    )
    ap.add_argument("--entities", nargs="*")
    ap.add_argument("--entity")
    ap.add_argument("--criteria", nargs="*")
    ap.add_argument("--topic")
    ap.add_argument("--urls", nargs="*", help="Research URLs (max 3)")
    ap.add_argument("--format", default="markdown")
    ap.add_argument("--tone", default="analyst")
    args = ap.parse_args()

    user_input = build_call(
        args.cmd,
        entities=args.entities,
        entity=args.entity,
        criteria=args.criteria,
        topic=args.topic,
        urls=args.urls[:3] if args.urls and len(args.urls) > 3 else args.urls,
        fmt=args.format,
        tone=args.tone,
    )

    if args.cmd == "CI_patent":
        import asyncio

        from ci_agent.patent_search_mcp import search_patents

        patent_data = asyncio.run(search_patents(args.entity))
        user_input = (
            f"<patent_search_results>\n{patent_data}\n</patent_search_results>\n\n" + user_input
        )

    if args.cmd == "CI_spending":
        import asyncio

        from ci_agent.usaspending_mcp import search_usaspending

        spending_data = asyncio.run(search_usaspending(args.entity))
        user_input = (
            f"<spending_search_results>\n{spending_data}\n</spending_search_results>\n\n"
            + user_input
        )

    if args.cmd == "CI_all":
        import asyncio

        from ci_agent.patent_search_mcp import search_patents
        from ci_agent.usaspending_mcp import search_usaspending

        async def run_all():
            return await asyncio.gather(
                search_patents(args.entity),
                search_usaspending(args.entity),
            )

        patent_data, spending_data = asyncio.run(run_all())

        user_input = (
            f"<patent_search_results>\n{patent_data}\n</patent_search_results>\n"
            f"<spending_search_results>\n{spending_data}\n</spending_search_results>\n\n"
            + user_input
        )

    result, _ = generate_from_prompt(user_input)
    print(result)


if __name__ == "__main__":
    main()
