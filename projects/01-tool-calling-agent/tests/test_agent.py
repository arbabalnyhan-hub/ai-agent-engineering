import unittest

from tool_agent.agent import Agent
from tool_agent.registry import Tool, ToolRegistry


class FakeModel:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.calls = 0
        self.received_messages = []

    def chat(self, messages, tools):
        self.calls += 1
        self.received_messages.append(messages)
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
        self.registry.register(
            Tool(
                name="multiply",
                description="Multiply two numbers.",
                parameters={
                    "type": "object",
                    "properties": {
                        "a": {"type": "number"},
                        "b": {"type": "number"},
                    },
                    "required": ["a", "b"],
                },
                handler=lambda a, b: a * b,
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

    def test_executes_multiple_tools_in_one_model_turn(self):
        model = FakeModel(
            [
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "id": "toolu_add",
                            "function": {
                                "name": "add",
                                "arguments": {"a": 4, "b": 5},
                            },
                        },
                        {
                            "id": "toolu_multiply",
                            "function": {
                                "name": "multiply",
                                "arguments": {"a": 4, "b": 5},
                            },
                        },
                    ],
                },
                {
                    "role": "assistant",
                    "content": "Addition is 9 and multiplication is 20.",
                },
            ]
        )

        answer = Agent(model, self.registry).run(
            "Add 4 and 5, and multiply 4 by 5."
        )

        self.assertEqual(answer, "Addition is 9 and multiplication is 20.")
        tool_messages = [
            message
            for message in model.received_messages[1]
            if message.get("role") == "tool"
        ]
        self.assertEqual(
            [message["tool_use_id"] for message in tool_messages],
            ["toolu_add", "toolu_multiply"],
        )
        self.assertIn('"result": 9', tool_messages[0]["content"])
        self.assertIn('"result": 20', tool_messages[1]["content"])

    def test_returns_tool_failure_to_model_without_crashing_loop(self):
        model = FakeModel(
            [
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "id": "toolu_unknown",
                            "function": {
                                "name": "not_registered",
                                "arguments": {},
                            },
                        }
                    ],
                },
                {
                    "role": "assistant",
                    "content": "That tool is not available.",
                },
            ]
        )

        answer = Agent(model, self.registry).run("Use the unavailable tool.")

        self.assertEqual(answer, "That tool is not available.")
        tool_messages = [
            message
            for message in model.received_messages[1]
            if message.get("role") == "tool"
        ]
        self.assertEqual(len(tool_messages), 1)
        self.assertIn('"ok": false', tool_messages[0]["content"])
        self.assertIn("not allow-listed", tool_messages[0]["content"])

    def test_emits_tool_execution_event(self):
        events = []
        model = FakeModel(
            [
                {
                    "role": "assistant",
                    "content": "",
                    "tool_calls": [
                        {
                            "id": "toolu_event",
                            "function": {
                                "name": "add",
                                "arguments": {"a": 10, "b": 7},
                            },
                        }
                    ],
                },
                {"role": "assistant", "content": "The result is 17."},
            ]
        )
        agent = Agent(
            model,
            self.registry,
            on_tool_result=lambda name, payload: events.append((name, payload)),
        )

        self.assertEqual(agent.run("Add 10 and 7."), "The result is 17.")
        self.assertEqual(events, [("add", {"ok": True, "result": 17})])

    def test_retains_context_between_user_turns(self):
        model = FakeModel(
            [
                {"role": "assistant", "content": "Your name is Arbab."},
                {"role": "assistant", "content": "You told me your name is Arbab."},
            ]
        )
        agent = Agent(model, self.registry)

        first = agent.run("My name is Arbab.")
        second = agent.run("What is my name?")

        self.assertEqual(first, "Your name is Arbab.")
        self.assertEqual(second, "You told me your name is Arbab.")
        second_call_messages = model.received_messages[1]
        user_messages = [
            message["content"]
            for message in second_call_messages
            if message.get("role") == "user"
            and isinstance(message.get("content"), str)
        ]
        self.assertEqual(user_messages, ["My name is Arbab.", "What is my name?"])

    def test_reset_conversation_clears_session_history(self):
        model = FakeModel(
            [
                {"role": "assistant", "content": "Hello, Arbab."},
                {"role": "assistant", "content": "I do not know your name yet."},
            ]
        )
        agent = Agent(model, self.registry)
        agent.run("My name is Arbab.")
        agent.reset_conversation()
        answer = agent.run("What is my name?")

        self.assertEqual(answer, "I do not know your name yet.")
        user_messages = [
            message["content"]
            for message in model.received_messages[1]
            if message.get("role") == "user"
            and isinstance(message.get("content"), str)
        ]
        self.assertEqual(user_messages, ["What is my name?"])

    def test_trims_oldest_turns_to_configured_limit(self):
        model = FakeModel(
            [
                {"role": "assistant", "content": "First answer."},
                {"role": "assistant", "content": "Second answer."},
                {"role": "assistant", "content": "Third answer."},
            ]
        )
        agent = Agent(model, self.registry, max_history_turns=2)
        agent.run("First question.")
        agent.run("Second question.")
        agent.run("Third question.")

        latest_user_messages = [
            message["content"]
            for message in model.received_messages[2]
            if message.get("role") == "user"
            and isinstance(message.get("content"), str)
        ]
        self.assertEqual(
            latest_user_messages,
            ["Second question.", "Third question."],
        )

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
