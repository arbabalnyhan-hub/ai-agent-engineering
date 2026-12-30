import unittest

from tool_agent.agent import Agent
from tool_agent.registry import Tool, ToolRegistry


class FakeModel:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = 0

    def chat(self, messages, tools):
        self.calls += 1
        return next(self.responses)


class AgentTests(unittest.TestCase):
    def setUp(self):
        self.registry = ToolRegistry()
        self.registry.register(
            Tool(
                name="add",
                description="Add two numbers.",
                parameters={
                    "type": "object",
                    "properties": {
                        "a": {"type": "number"},
                        "b": {"type": "number"},
                    },
                    "required": ["a", "b"],
                },
                handler=lambda a, b: a + b,
            )
        )

    def test_executes_tool_then_returns_final_answer(self):
        model = FakeModel(
            [
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "id": "toolu_test_123",
                            "function": {
                                "name": "add",
                                "arguments": {"a": 4, "b": 5},
                            },
                        }
                    ],
                },
                {"role": "assistant", "content": "The result is 9."},
            ]
        )
        agent = Agent(model, self.registry)
        self.assertEqual(agent.run("What is 4 + 5?"), "The result is 9.")
        self.assertEqual(model.calls, 2)

    def test_rejects_empty_user_message(self):
        agent = Agent(FakeModel([]), self.registry)
        with self.assertRaises(ValueError):
            agent.run("   ")

    def test_enforces_tool_round_limit(self):
        response = {
            "role": "assistant",
            "content": "",
            "tool_calls": [
                {
                    "id": "toolu_test_456",
                    "function": {
                        "name": "add",
                        "arguments": {"a": 1, "b": 1},
                    },
                }
            ],
        }
        agent = Agent(FakeModel([response]), self.registry, max_tool_rounds=1)
        with self.assertRaises(RuntimeError):
            agent.run("Continue calculating.")


if __name__ == "__main__":
    unittest.main()
