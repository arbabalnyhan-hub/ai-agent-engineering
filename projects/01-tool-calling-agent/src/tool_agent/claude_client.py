"""Anthropic Claude adapter for the provider-independent agent loop."""
import os
from typing import Any

import anthropic


class ClaudeClient:
    """Translate between the local agent protocol and Anthropic Messages API."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        max_tokens: int = 1024,
    ) -> None:
        key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not key:
            raise ValueError("ANTHROPIC_API_KEY is required.")
        self.client = anthropic.Anthropic(api_key=key)
        self.model = model or os.getenv(
            "ANTHROPIC_MODEL", "claude-sonnet-4-5"
        )
        self.max_tokens = max_tokens

    @staticmethod
    def _to_anthropic_tools(
        tools: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        converted = []
        for item in tools:
            function = item["function"]
            converted.append(
                {
                    "name": function["name"],
                    "description": function["description"],
                    "input_schema": function["parameters"],
                }
            )
        return converted

    def chat(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> dict[str, Any]:
        system_parts = [
            str(message["content"])
            for message in messages
            if message["role"] == "system"
        ]
        conversation: list[dict[str, Any]] = []
        pending_tool_results: list[dict[str, Any]] = []

        for message in messages:
            role = message["role"]
            if role == "system":
                continue
            if role == "user":
                conversation.append(
                    {"role": "user", "content": message["content"]}
                )
            elif role == "assistant":
                # Assistant messages are preserved as text. Tool calls from prior
                # turns are represented by the following tool result messages.
                content = message.get("content") or ""
                if content:
                    conversation.append(
                        {"role": "assistant", "content": content}
                    )
            elif role == "tool":
                pending_tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": message["tool_use_id"],
                        "content": message["content"],
                    }
                )

        # The tool result blocks must be sent in a user message immediately
        # after the assistant message containing the corresponding tool_use.
        if pending_tool_results:
            conversation.append(
                {"role": "user", "content": pending_tool_results}
            )

        response = self.client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system="\n\n".join(system_parts),
            messages=conversation,
            tools=self._to_anthropic_tools(tools),
        )

        text_parts: list[str] = []
        tool_calls: list[dict[str, Any]] = []
        for block in response.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append(
                    {
                        "id": block.id,
                        "function": {
                            "name": block.name,
                            "arguments": block.input,
                        },
                    }
                )

        return {
            "role": "assistant",
            "content": "\n".join(text_parts),
            "tool_calls": tool_calls,
        }
