from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator

from neo4j import GraphDatabase, Driver, Session

from .config import get_neo4j_config

_driver: Driver | None = None


def get_driver() -> Driver:
    global _driver
    if _driver is None:
        cfg = get_neo4j_config()
        _driver = GraphDatabase.driver(cfg.uri, auth=(cfg.username, cfg.password))
    return _driver


@contextmanager
def get_session() -> Iterator[Session]:
    driver = get_driver()
    session = driver.session()
    try:
        yield session
    finally:
        session.close()


def ensure_schema() -> None:
    """Create helpful constraints for idempotent merges."""
    cypher = (
        "CREATE CONSTRAINT entity_uid_unique IF NOT EXISTS "
        "FOR (e:Entity) REQUIRE e.uid IS UNIQUE"
    )
    with get_session() as s:
        s.run(cypher).consume()
