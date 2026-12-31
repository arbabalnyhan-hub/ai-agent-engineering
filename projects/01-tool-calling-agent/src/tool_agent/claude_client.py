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
        self.model = model or os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-6")
        self.max_tokens = max_tokens

    @staticmethod
    def _to_anthropic_tools(
        tools: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        return [
            {
                "name": item["function"]["name"],
                "description": item["function"]["description"],
                "input_schema": item["function"]["parameters"],
            }
            for item in tools
        ]

    def chat(
        self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]
    ) -> dict[str, Any]:
        system_parts = [
            str(message["content"])
            for message in messages
            if message["role"] == "system"
        ]

        # Convert the internal history while preserving the exact assistant
        # tool_use blocks and their IDs required by Anthropic's tool_result API.
        conversation: list[dict[str, Any]] = []
        for message in messages:
            role = message["role"]

            if role == "system":
                continue

            if role == "user":
                conversation.append(
                    {"role": "user", "content": message["content"]}
                )
                continue

            if role == "assistant":
                assistant_content: list[dict[str, Any]] = []
                text = message.get("content") or ""
                if text:
                    assistant_content.append({"type": "text", "text": text})

                for call in message.get("tool_calls") or []:
                    function = call.get("function", {})
                    assistant_content.append(
                        {
                            "type": "tool_use",
                            "id": call["id"],
                            "name": function["name"],
                            "input": function.get("arguments", {}),
                        }
                    )

                if assistant_content:
                    conversation.append(
                        {"role": "assistant", "content": assistant_content}
                    )
                continue

            if role == "tool":
                # Tool result blocks for one assistant turn are combined below
                # into one user message, as required by the Messages API.
                result_block = {
                    "type": "tool_result",
                    "tool_use_id": message["tool_use_id"],
                    "content": message["content"],
                }
                if (
                    conversation
                    and conversation[-1]["role"] == "user"
                    and isinstance(conversation[-1]["content"], list)
                    and conversation[-1]["content"]
                    and conversation[-1]["content"][0].get("type") == "tool_result"
                ):
                    conversation[-1]["content"].append(result_block)
                else:
                    conversation.append(
                        {"role": "user", "content": [result_block]}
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
