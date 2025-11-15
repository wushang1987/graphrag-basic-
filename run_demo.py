from __future__ import annotations

import argparse
from rich import print as rprint

from src.ingest import ingest_sample
from src.query import answer


def main():
    parser = argparse.ArgumentParser(description="Ingest sample graph and run a query")
    parser.add_argument(
        "--question",
        default="Who leads the robotics team at Contoso and what do they build?",
        help="Question to ask after ingestion",
    )
    args = parser.parse_args()

    rprint("[bold]Step 1/2[/bold] Ingesting sample data...")
    ingest_sample()

    rprint("\n[bold]Step 2/2[/bold] Asking the LLM with graph context...")
    ans = answer(args.question)
    rprint("\n[bold green]Answer:[/bold green] " + ans)


if __name__ == "__main__":
    main()
