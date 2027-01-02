import tempfile
import unittest
from pathlib import Path

from tool_agent.agent import Agent
from tool_agent.memory import MemoryStore
from tool_agent.tools import build_registry


class FakeModel:
    def __init__(self, tool_name, arguments):
        self.tool_name = tool_name
        self.arguments = arguments
        self.calls = 0
        self.received_messages = []

    def chat(self, messages, tools):
        self.calls += 1
        self.received_messages.append(messages)
        if self.calls == 1:
            return {
                "role": "assistant",
                "content": "",
                "tool_calls": [{
                    "id": "toolu_memory_policy",
                    "function": {
                        "name": self.tool_name,
                        "arguments": self.arguments,
                    },
                }],
            }
        return {"role": "assistant", "content": "Operation checked."}


class MemoryAgentPolicyTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        database = Path(self.temp_dir.name) / "memory.sqlite3"
        self.store = MemoryStore(database)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_agent_blocks_model_save_without_current_user_consent(self):
        model = FakeModel(
            "remember_information",
            {"content": "Project code is ORBIT-7391.", "tags": "project"},
        )
        agent = Agent(model, build_registry(self.store))

        agent.run("My project code is ORBIT-7391.")

        self.assertEqual(self.store.search("ORBIT-7391"), [])
        tool_message = next(
            message for message in model.received_messages[1]
            if message.get("role") == "tool"
        )
        self.assertIn("explicit request", tool_message["content"])

    def test_agent_allows_explicit_user_save_request(self):
        model = FakeModel(
            "remember_information",
            {"content": "Project code is ORBIT-7391.", "tags": "project"},
        )
        agent = Agent(
            model,
            build_registry(self.store),
            approve_memory_operation=lambda name, args: True,
        )

        agent.run("Please remember that my project code is ORBIT-7391.")

        self.assertEqual(len(self.store.search("ORBIT-7391")), 1)

    def test_agent_blocks_explicit_save_when_user_rejects_approval(self):
        model = FakeModel(
            "remember_information",
            {"content": "Project code is ORBIT-7391.", "tags": "project"},
        )
        agent = Agent(
            model,
            build_registry(self.store),
            approve_memory_operation=lambda name, args: False,
        )

        agent.run("Please remember that my project code is ORBIT-7391.")

        self.assertEqual(self.store.search("ORBIT-7391"), [])

    def test_agent_blocks_memory_write_when_approval_handler_missing(self):
        model = FakeModel(
            "remember_information",
            {"content": "Project code is ORBIT-7391.", "tags": "project"},
        )
        agent = Agent(model, build_registry(self.store))

        agent.run("Please remember that my project code is ORBIT-7391.")

        self.assertEqual(self.store.search("ORBIT-7391"), [])

    def test_agent_requires_approval_before_updating_memory(self):
        saved = self.store.remember("Original project name.", ["project"])
        model = FakeModel(
            "update_memory",
            {"memory_id": saved["id"], "content": "Updated project name."},
        )
        approvals = []
        agent = Agent(
            model,
            build_registry(self.store),
            approve_memory_operation=lambda name, args: approvals.append((name, args)) or True,
        )

        agent.run(f"Please update memory {saved['id']} with the new project name.")

        updated = self.store.search("Updated project name.")
        self.assertEqual(len(updated), 1)
        self.assertEqual(updated[0]["content"], "Updated project name.")
        self.assertEqual(approvals[0][0], "update_memory")

    def test_agent_requires_approval_before_deleting_memory(self):
        saved = self.store.remember("Temporary project note.", ["project"])
        model = FakeModel(
            "forget_memory",
            {"memory_id": saved["id"]},
        )
        approvals = []
        agent = Agent(
            model,
            build_registry(self.store),
            approve_memory_operation=lambda name, args: approvals.append((name, args)) or True,
        )

        agent.run(f"Please forget memory {saved['id']}.")

        self.assertEqual(self.store.search("Temporary project note."), [])
        self.assertEqual(approvals[0][0], "forget_memory")

    def test_agent_blocks_credential_save_even_with_explicit_request(self):
        model = FakeModel(
            "remember_information",
            {"content": "My password is hunter2.", "tags": "account"},
        )
        agent = Agent(model, build_registry(self.store))

        agent.run("Please remember my password.")

        self.assertEqual(self.store.search("hunter2"), [])
        tool_message = next(
            message for message in model.received_messages[1]
            if message.get("role") == "tool"
        )
        self.assertIn("credential or secret", tool_message["content"])


if __name__ == "__main__":
    unittest.main()
