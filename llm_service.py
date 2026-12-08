"""LLM provider service for the Local Factory Operations Assistant.

Ollama is the default provider so the lab can run locally without sending
factory data to an external AI service. OpenAI can be enabled by setting
MODEL_PROVIDER=openai and OPENAI_API_KEY in .env, or from the Streamlit sidebar.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()


class LLMServiceError(RuntimeError):
    """Raised when the selected model provider cannot return a response."""


@dataclass
class LLMSettings:
    provider: str = os.getenv("MODEL_PROVIDER", "ollama")
    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    ollama_model: str = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    temperature: float = float(os.getenv("MODEL_TEMPERATURE", "0.25"))
    max_tokens: int = int(os.getenv("MAX_TOKENS", "900"))


class FactoryLLMClient:
    """Small provider adapter that supports Ollama and OpenAI chat models."""

    def __init__(self, settings: Optional[LLMSettings] = None):
        self.settings = settings or LLMSettings()
        self.settings.provider = self.settings.provider.strip().lower()

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        """Generate a response using the configured provider."""
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        if self.settings.provider == "ollama":
            return self._generate_with_ollama(messages)
        if self.settings.provider == "openai":
            return self._generate_with_openai(messages)

        raise LLMServiceError(
            f"Unsupported provider '{self.settings.provider}'. Use 'ollama' or 'openai'."
        )

    def _generate_with_ollama(self, messages: List[Dict[str, str]]) -> str:
        url = self.settings.ollama_base_url.rstrip("/") + "/api/chat"
        payload: Dict[str, Any] = {
            "model": self.settings.ollama_model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": self.settings.temperature,
                "num_predict": self.settings.max_tokens,
            },
        }

        try:
            response = requests.post(url, json=payload, timeout=120)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise LLMServiceError(
                "Could not reach Ollama. Make sure Ollama is running and the model is pulled. "
                f"Tried: {url}. Details: {exc}"
            ) from exc

        data = response.json()
        message = data.get("message", {})
        content = message.get("content", "").strip()
        if not content:
            raise LLMServiceError("Ollama returned an empty response.")
        return content

    def _generate_with_openai(self, messages: List[Dict[str, str]]) -> str:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise LLMServiceError(
                "OPENAI_API_KEY is missing. Add it to .env or choose Ollama in the sidebar."
            )

        try:
            from openai import OpenAI
        except ImportError as exc:
            raise LLMServiceError(
                "The openai package is not installed. Run: pip install openai"
            ) from exc

        client = OpenAI(api_key=api_key)
        try:
            response = client.chat.completions.create(
                model=self.settings.openai_model,
                messages=messages,
                temperature=self.settings.temperature,
                max_tokens=self.settings.max_tokens,
            )
        except Exception as exc:  # OpenAI SDK exposes several provider-specific errors.
            raise LLMServiceError(f"OpenAI request failed: {exc}") from exc

        content = response.choices[0].message.content or ""
        content = content.strip()
        if not content:
            raise LLMServiceError("OpenAI returned an empty response.")
        return content


def check_ollama_connection(base_url: str) -> Dict[str, Any]:
    """Return a lightweight Ollama health summary for the sidebar."""
    try:
        response = requests.get(base_url.rstrip("/") + "/api/tags", timeout=5)
        response.raise_for_status()
        data = response.json()
        models = [item.get("name", "unknown") for item in data.get("models", [])]
        return {"ok": True, "models": models}
    except Exception as exc:
        return {"ok": False, "models": [], "error": str(exc)}


def pretty_json(data: Any) -> str:
    """Return stable JSON for prompt context and debugging."""
    return json.dumps(data, indent=2, ensure_ascii=False)
