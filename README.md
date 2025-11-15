# GraphRAG Basic (Neo4j + LLM)

A minimal Graph RAG starter that:

- Connects to a Neo4j graph database
- Connects to an LLM (OpenAI or Azure OpenAI)
- Ingests a tiny knowledge graph
- Answers questions by retrieving relevant graph context and prompting the LLM

Tested on Windows PowerShell. Adjust commands for your shell if needed.

## Prerequisites

- Python 3.10+
- Neo4j 5.x (AuraDB or self-hosted). You need the URI, username, and password.
- One LLM provider:
  - OpenAI API key; OR
  - Azure OpenAI endpoint, API key, API version, and deployment name

## Setup

1. Clone or open this folder in VS Code.
2. Create and populate a `.env` from the example:

```powershell
Copy-Item .env.example .env
# Then edit .env to fill your keys and Neo4j credentials
```

3. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
. .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

4. Run the demo (ingest + ask a question):

```powershell
python run_demo.py --question "What does Contoso build and who leads it?"
```

If you want to run ingestion only or query only:

```powershell
# Ingest sample data
python -m src.ingest

# Ask a question
python -m src.query --question "Who leads the robotics team?"
```

## Configuration

- `.env` controls both the LLM provider and the Neo4j connection.
- If Azure env vars are set, Azure OpenAI is used; otherwise OpenAI is used.

## How it works

- `src/ingest.py` creates a simple graph `(Entity {name, type})-[RELATED {kind}]->(Entity)` from `data/sample_knowledge.json`.
- `src/query.py` uses the LLM to extract entity names from your question, fetches a small neighborhood from Neo4j via Cypher, then prompts the LLM with that context to produce an answer.

## Troubleshooting

- Connection refused to Neo4j: verify `NEO4J_URI`, `USERNAME`, `PASSWORD`, and ensure the database is reachable.
- Invalid LLM credentials: ensure your keys/endpoint are correct in `.env`.
- SSL issues with `neo4j+s`: switch to `neo4j://` if using a local unsecured dev instance.

## Next steps

- Replace the sample data with your own content and richer schema.
- Add embeddings and vector search in Neo4j 5.11+ to improve retrieval quality.
- Add streaming responses and citations.
