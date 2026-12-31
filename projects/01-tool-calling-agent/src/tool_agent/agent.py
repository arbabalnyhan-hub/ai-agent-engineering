"""Provider-independent agent loop for bounded tool execution."""
import json
from typing import Any, Callable, Protocol

from .registry import ToolError, ToolRegistry


class ChatModel(Protocol):
    def chat(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> dict[str, Any]:
        """Return an assistant message in the internal tool-call format."""


class Agent:
    def __init__(
        self,
        model: ChatModel,
        registry: ToolRegistry,
        max_tool_rounds: int = 4,
        on_tool_result: Callable[[str, dict[str, Any]], None] | None = None,
    ) -> None:
        if max_tool_rounds < 1:
            raise ValueError("max_tool_rounds must be at least 1.")
        self.model = model
        self.registry = registry
        self.max_tool_rounds = max_tool_rounds
        self.on_tool_result = on_tool_result

    def run(self, user_message: str) -> str:
        if not user_message.strip():
            raise ValueError("The user message cannot be empty.")

        messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": (
                    "You are a careful assistant. Use available tools when needed. "
                    "Never claim a tool ran unless you receive its result."
                ),
            },
            {"role": "user", "content": user_message},
        ]

        for _ in range(self.max_tool_rounds):
            response = self.model.chat(messages, self.registry.schemas())
            calls = response.get("tool_calls") or []
            messages.append(response)
            if not calls:
                return response.get("content", "") or ""

            # The Claude adapter needs the exact assistant tool-use block IDs
            # to return corresponding tool_result blocks on the next API call.
            for call in calls:
                function = call.get("function", {})
                name = function.get("name", "")
                arguments = function.get("arguments", {})
                try:
                    result = self.registry.execute(name, arguments)
                    payload = {"ok": True, "result": result}
                except ToolError as exc:
                    payload = {"ok": False, "error": str(exc)}

                if self.on_tool_result is not None:
                    self.on_tool_result(name, payload)

                messages.append(
                    {
                        "role": "tool",
                        "tool_use_id": call.get("id"),
                        "tool_name": name,
                        "content": json.dumps(payload, ensure_ascii=False),
                    }
                )

        raise RuntimeError(
            f"Agent reached maximum tool rounds ({self.max_tool_rounds})."
        )
