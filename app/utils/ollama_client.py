import json
import os

import requests

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")


def is_available() -> bool:
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=3)
        return r.status_code == 200
    except Exception:
        return False


def get_available_models() -> list[str]:
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if r.status_code == 200:
            return [m["name"] for m in r.json().get("models", [])]
    except Exception:
        pass
    return []


def generate(prompt: str, system: str | None = None, model: str | None = None) -> str:
    """Single non-streaming generation. Returns the full response string."""
    payload: dict = {
        "model": model or OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }
    if system:
        payload["system"] = system
    try:
        r = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json=payload,
            timeout=90,
        )
        r.raise_for_status()
        return r.json().get("response", "")
    except Exception as exc:
        return f"[Could not reach Ollama: {exc}]"


def stream_chat(messages: list[dict], model: str | None = None):
    """
    Streaming chat. Yields text chunks as they arrive.
    messages: list of {"role": "system"|"user"|"assistant", "content": str}
    """
    payload = {
        "model": model or OLLAMA_MODEL,
        "messages": messages,
        "stream": True,
    }
    try:
        with requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            stream=True,
            timeout=120,
        ) as resp:
            resp.raise_for_status()
            for raw_line in resp.iter_lines():
                if not raw_line:
                    continue
                try:
                    chunk = json.loads(raw_line)
                    delta = chunk.get("message", {}).get("content", "")
                    if delta:
                        yield delta
                    if chunk.get("done"):
                        break
                except json.JSONDecodeError:
                    continue
    except Exception as exc:
        yield f"\n\n[Ollama connection error: {exc}]"
