from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, Any

from rich import print as rprint

from .neo4j_client import get_session, ensure_schema

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "sample_knowledge.json"


def _uid(name: str, etype: str) -> str:
    return f"{etype}:{name}".lower()


def ingest_sample(data_path: Path = DATA_PATH) -> None:
    if not data_path.exists():
        raise FileNotFoundError(f"Sample data not found at {data_path}")

    with data_path.open("r", encoding="utf-8") as f:
        data: Dict[str, Any] = json.load(f)

    ensure_schema()

    nodes = data.get("nodes", [])
    rels = data.get("relationships", [])

    rprint(f"[cyan]Ingesting {len(nodes)} nodes and {len(rels)} relationships...[/cyan]")

    with get_session() as s:
        # Upsert nodes
        for n in nodes:
            name = n["name"].strip()
            etype = n.get("type", "Entity").strip()
            uid = _uid(name, etype)
            props = {k: v for k, v in n.items() if k not in {"name", "type"}}
            s.run(
                """
                MERGE (e:Entity {uid: $uid})
                SET e.name = $name, e.type = $type
                SET e += $props
                """,
                uid=uid,
                name=name,
                type=etype,
                props=props,
            ).consume()

        # Upsert relationships
        for r in rels:
            src = r["source"].strip()
            src_type = r.get("source_type", "Entity").strip()
            dst = r["target"].strip()
            dst_type = r.get("target_type", "Entity").strip()
            kind = r.get("kind", "RELATED").strip()

            s.run(
                """
                MERGE (a:Entity {uid: $src_uid})
                MERGE (b:Entity {uid: $dst_uid})
                MERGE (a)-[rel:RELATED {kind: $kind}]->(b)
                """,
                src_uid=_uid(src, src_type),
                dst_uid=_uid(dst, dst_type),
                kind=kind,
            ).consume()

    rprint("[green]Ingestion complete.[/green]")


if __name__ == "__main__":
    ingest_sample()
