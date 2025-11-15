from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load .env if present
load_dotenv(override=False)


@dataclass
class Neo4jConfig:
    uri: str
    username: str
    password: str


@dataclass
class OpenAIConfig:
    api_key: str
    model: str = "gpt-4o-mini"


@dataclass
class AzureOpenAIConfig:
    endpoint: str
    api_key: str
    api_version: str
    deployment: str


def get_neo4j_config() -> Neo4jConfig:
    uri = os.getenv("NEO4J_URI", "")
    username = os.getenv("NEO4J_USERNAME", "")
    password = os.getenv("NEO4J_PASSWORD", "")
    if not uri or not username or not password:
        raise ValueError(
            "Missing Neo4j config. Set NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD in .env"
        )
    return Neo4jConfig(uri=uri, username=username, password=password)


def get_llm_config():
    """Return either AzureOpenAIConfig or OpenAIConfig depending on env vars."""
    azure_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
    azure_key = os.getenv("AZURE_OPENAI_API_KEY")
    if azure_endpoint and azure_key:
        api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")
        deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o-mini")
        return AzureOpenAIConfig(
            endpoint=azure_endpoint,
            api_key=azure_key,
            api_version=api_version,
            deployment=deployment,
        )

    # Fallback to OpenAI
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key:
        raise ValueError(
            "Missing LLM config. Set OPENAI_API_KEY or Azure OpenAI variables in .env"
        )
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    return OpenAIConfig(api_key=openai_key, model=model)
