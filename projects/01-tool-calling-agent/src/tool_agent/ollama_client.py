"""Minimal Ollama HTTP adapter using only the Python standard library."""
import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

class OllamaError(RuntimeError):
    """Raised when Ollama cannot complete a request."""

class OllamaClient:
    def __init__(self, host: str = "http://127.0.0.1:11434",
                 model: str = "qwen3:4b", timeout: int = 120) -> None:
        self.host = host.rstrip("/")
        self.model = model
        self.timeout = timeout

    def chat(self, messages: list[dict[str, Any]],
             tools: list[dict[str, Any]]) -> dict[str, Any]:
        payload = {"model": self.model, "messages": messages,
                   "tools": tools, "stream": False}
        request = Request(
            self.host + "/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise OllamaError(f"Ollama HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError) as exc:
            raise OllamaError(
                f"Cannot reach Ollama at {self.host}. Check that it is running."
            ) from exc
        if not isinstance(result, dict) or not isinstance(result.get("message"), dict):
            raise OllamaError("Ollama returned an unexpected response.")
        return result["message"]
