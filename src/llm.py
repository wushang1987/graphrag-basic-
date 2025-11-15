from __future__ import annotations

import json
from typing import List, Dict, Any

from rich import print as rprint

from .config import get_llm_config, OpenAIConfig, AzureOpenAIConfig


class LLMClient:
    def __init__(self):
        cfg = get_llm_config()
        self.provider = "azure" if isinstance(cfg, AzureOpenAIConfig) else "openai"
        if self.provider == "azure":
            from openai import AzureOpenAI  # lazy import

            self.client = AzureOpenAI(
                api_key=cfg.api_key,
                api_version=cfg.api_version,
                azure_endpoint=cfg.endpoint,
            )
            self.model = cfg.deployment
        else:
            from openai import OpenAI  # lazy import

            self.client = OpenAI(api_key=cfg.api_key)
            self.model = cfg.model

    def chat(self, system: str, user: str, temperature: float = 0.2) -> str:
        resp = self.client.chat.completions.create(
            model=self.model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        )
        return resp.choices[0].message.content or ""

    def extract_entities(self, question: str) -> List[str]:
        """
        Ask the LLM to extract key entities/terms from the question.
        Returns a list of names (lowercased) suitable for a WHERE IN Cypher clause.
        """
        system = (
            "You extract concise entity names from a user question. "
            "Return a strict JSON object with an 'entities' array of short names."
        )
        user = (
            "Question: \n" + question +
            "\n\nRespond ONLY with JSON like {\"entities\":[\"name1\",\"name2\"]}."
        )
        text = self.chat(system=system, user=user, temperature=0.0)
        try:
            data = json.loads(text)
            ents = data.get("entities", [])
            return [str(e).strip().lower() for e in ents if isinstance(e, str)]
        except Exception:
            # Fallback: pick a few keywords split by spaces
            rprint("[yellow]Warning: LLM did not return valid JSON; falling back to simple keywords.[/yellow]")
            words = [w.strip(" ,.?;:!()").lower() for w in question.split()]
            # naive filter: keep words with length>3
            return [w for w in words if len(w) > 3][:5]

    def answer_with_context(self, question: str, context: str) -> str:
        system = (
            "You are a helpful assistant that answers ONLY using the provided graph context. "
            "If the answer isn't in the context, say you don't know. Be concise."
        )
        user = (
            "Context:\n" + context + "\n\nQuestion: " + question +
            "\n\nAnswer in 3-6 sentences and mention the key entities when helpful."
        )
        return self.chat(system=system, user=user, temperature=0.2)
