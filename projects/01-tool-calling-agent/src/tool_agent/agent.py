"""Provider-independent agent loop with bounded session conversation memory."""
import json
from typing import Any, Callable, Protocol

from .memory_policy import authorize_memory_tool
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
        max_history_turns: int = 10,
        approve_memory_operation: Callable[[str, dict[str, Any]], bool] | None = None,
    ) -> None:
        if max_tool_rounds < 1:
            raise ValueError("max_tool_rounds must be at least 1.")
        if max_history_turns < 1:
            raise ValueError("max_history_turns must be at least 1.")
        self.model = model
        self.registry = registry
        self.max_tool_rounds = max_tool_rounds
        self.on_tool_result = on_tool_result
        self.max_history_turns = max_history_turns
        self.approve_memory_operation = approve_memory_operation
        self._messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": (
                    "You are a careful assistant. Use available tools when needed. "
                    "Never claim a tool ran unless you receive its result. "
                    "Persistent memory policy: save information only when the user "
                    "explicitly asks you to remember or save it. Never store passwords, "
                    "API keys, authentication tokens, or other credentials. Search saved "
                    "memories when they are clearly relevant to the user's request. "
                    "Update or delete a saved memory only when the user explicitly asks. "
                    "When saving, updating, or deleting, report the tool's actual result."
                ),
            }
        ]

    def reset_conversation(self) -> None:
        """Clear this agent instance's session history."""
        system_message = self._messages[0]
        self._messages = [system_message]

    def _trim_history(self) -> None:
        """Keep the newest complete user turns, including their tool exchanges."""
        user_turn_starts = [
            index
            for index, message in enumerate(self._messages)
            if message.get("role") == "user" and isinstance(message.get("content"), str)
        ]
        if len(user_turn_starts) <= self.max_history_turns:
            return
        keep_from = user_turn_starts[-self.max_history_turns]
        self._messages = [self._messages[0], *self._messages[keep_from:]]

    def run(self, user_message: str) -> str:
        if not user_message.strip():
            raise ValueError("The user message cannot be empty.")

        self._messages.append({"role": "user", "content": user_message})
        self._trim_history()

        for _ in range(self.max_tool_rounds):
            response = self.model.chat(self._messages, self.registry.schemas())
            calls = response.get("tool_calls") or []
            self._messages.append(response)
            if not calls:
                answer = response.get("content", "") or ""
                self._trim_history()
                return answer

            for call in calls:
                function = call.get("function", {})
                name = function.get("name", "")
                arguments = function.get("arguments", {})
                try:
                    if name in {
                        "remember_information",
                        "update_memory",
                        "forget_memory",
                        "search_memories",
                    }:
                        allowed, reason = authorize_memory_tool(
                            name, user_message, arguments
                        )
                        if not allowed:
                            raise ToolError(reason)
                        if name in {
                            "remember_information",
                            "update_memory",
                            "forget_memory",
                        }:
                            if self.approve_memory_operation is None:
                                raise ToolError(
                                    "Blocked memory write: no approval handler is configured."
                                )
                            try:
                                approved = self.approve_memory_operation(name, arguments)
                            except Exception:
                                approved = False
                            if approved is not True:
                                raise ToolError(
                                    "Blocked memory write: the user did not approve this operation."
                                )
                    result = self.registry.execute(name, arguments)
                    payload = {"ok": True, "result": result}
                except ToolError as exc:
                    payload = {"ok": False, "error": str(exc)}
                except (ValueError, KeyError) as exc:
                    payload = {"ok": False, "error": str(exc)}

                if self.on_tool_result is not None:
                    self.on_tool_result(name, payload)

                self._messages.append(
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
