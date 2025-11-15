from __future__ import annotations

import argparse
from typing import List

from rich import print as rprint

from .llm import LLMClient
from .neo4j_client import get_session


def _fetch_context(entities: List[str]) -> str:
    if not entities:
        return "(no entities matched)"

    names = [e.lower() for e in entities]
    cypher = (
        """
        MATCH (e:Entity)
        WHERE toLower(e.name) IN $names
        OPTIONAL MATCH (e)-[r:RELATED]-(nbr:Entity)
        WITH e, collect(distinct {rel: type(r), kind: r.kind, other: {name:nbr.name, type:nbr.type}}) as rels
        RETURN e.name as name, e.type as type, rels
        LIMIT 50
        """
    )
    rows = []
    with get_session() as s:
        res = s.run(cypher, names=names)
        rows = list(res)

    if not rows:
        return "(no matching nodes found)"

    lines = []
    for rec in rows:
        name = rec["name"]
        etype = rec["type"]
        rels = rec["rels"] or []
        lines.append(f"Entity: {name} (type={etype})")
        for rel in rels:
            if not rel.get("other"):
                continue
            other = rel["other"]
            kind = rel.get("kind") or "RELATED"
            lines.append(f"  -[{kind}]- {other['name']} (type={other['type']})")
    return "\n".join(lines)


def answer(question: str) -> str:
    llm = LLMClient()
    ents = llm.extract_entities(question)
    rprint(f"[cyan]Entities extracted:[/cyan] {ents}")
    context = _fetch_context(ents)
    rprint("[cyan]Graph context:[/cyan]\n" + context)
    return llm.answer_with_context(question, context)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ask a question with GraphRAG context")
    parser.add_argument("--question", required=True, help="Your question")
    args = parser.parse_args()
    ans = answer(args.question)
    rprint("\n[bold green]Answer:[/bold green] " + ans)
