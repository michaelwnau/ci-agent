import argparse
import os

import dspy
from dotenv import load_dotenv
from rich.console import Console
from rich.markdown import Markdown

from src.agent import CompetitiveIntelligenceAgent
from src.core import GeminiGenAI


def main():
    load_dotenv()
    console = Console()

    parser = argparse.ArgumentParser(description="DSPy CI Agent - Google Gen AI Edition")
    parser.add_argument(
        "--task",
        choices=[
            "matrix",
            "landscape",
            "summary",
            "section",
            "playbook",
            "signals",
            "price_band",
            "compare",
        ],
        required=True,
    )
    parser.add_argument("--target", required=True, help="Entity or comma-separated entities")
    parser.add_argument("--criteria", help="Comma-separated criteria (for matrix only)")
    parser.add_argument("--model", default="gemini-2.0-flash-exp", help="Gemini model to use")

    args = parser.parse_args()

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        api_key = os.getenv("GOOGLE_API_KEY")  # Fallback to existing key if present

    if not api_key:
        console.print(
            "[bold red]Error:[/] GEMINI_API_KEY or GOOGLE_API_KEY environment variable not set."
        )
        return

    # Configure DSPy
    gemini = GeminiGenAI(model_name=args.model, api_key=api_key)
    dspy.settings.configure(lm=gemini)

    agent = CompetitiveIntelligenceAgent()

    console.print(f"[bold blue]Running Task:[/] {args.task} for [green]{args.target}[/]")

    with console.status("[bold green]Agent is thinking..."):
        result = agent(command=args.task, target=args.target, criteria=args.criteria)

    console.print("\n[bold]### Analysis Results ###[/]\n")

    if args.task == "matrix":
        console.print(Markdown(result.matrix_table))
        console.print("\n[bold]Rationale:[/]")
        console.print(result.analyst_rationale)
    elif args.task == "landscape":
        console.print(Markdown(result.landscape_table))
        console.print("\n[bold]Analyst Note:[/]")
        console.print(result.analyst_note)
    elif args.task == "compare":
        console.print(Markdown(result.comparison_table))
    elif args.task == "signals":
        console.print(Markdown(result.signals_table))
    elif args.task == "price_band":
        console.print(Markdown(result.pricing_analysis))
    else:
        console.print(Markdown(result.analysis))


if __name__ == "__main__":
    main()
