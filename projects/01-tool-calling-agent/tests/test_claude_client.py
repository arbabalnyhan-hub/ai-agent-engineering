import unittest
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from tool_agent.claude_client import ClaudeClient


class ClaudeClientTests(unittest.TestCase):
    def test_converts_tool_schema_to_anthropic_format(self):
        source = [
            {
                "type": "function",
                "function": {
                    "name": "add_numbers",
                    "description": "Add two numbers.",
                    "parameters": {
                        "type": "object",
                        "properties": {"a": {"type": "number"}},
                        "required": ["a"],
                    },
                },
            }
        ]
        converted = ClaudeClient._to_anthropic_tools(source)
        self.assertEqual(converted[0]["name"], "add_numbers")
        self.assertEqual(converted[0]["input_schema"], source[0]["function"]["parameters"])

    @patch("tool_agent.claude_client.anthropic.Anthropic")
    def test_maps_text_and_tool_use_blocks(self, anthropic_factory):
        fake_client = MagicMock()
        anthropic_factory.return_value = fake_client
        fake_client.messages.create.return_value = SimpleNamespace(
            content=[
                SimpleNamespace(type="text", text="I will calculate that."),
                SimpleNamespace(
                    type="tool_use",
                    id="toolu_123",
                    name="add_numbers",
                    input={"a": 7, "b": 8},
                ),
            ]
        )

        client = ClaudeClient(api_key="test-key", model="test-model")
        result = client.chat(
            [{"role": "system", "content": "Be careful."},
             {"role": "user", "content": "Add 7 and 8."}],
            [],
        )

        self.assertEqual(result["content"], "I will calculate that.")
        self.assertEqual(result["tool_calls"][0]["id"], "toolu_123")
        self.assertEqual(result["tool_calls"][0]["function"]["arguments"], {"a": 7, "b": 8})
        fake_client.messages.create.assert_called_once()

    def test_requires_api_key(self):
        with patch.dict("os.environ", {}, clear=True):
            with self.assertRaises(ValueError):
                ClaudeClient(api_key=None)


if __name__ == "__main__":
    unittest.main()
