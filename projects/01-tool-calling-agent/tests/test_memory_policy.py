import unittest

from tool_agent.memory_policy import authorize_memory_tool


class MemoryPolicyTests(unittest.TestCase):
    def test_allows_explicit_remember_request(self):
        allowed, _ = authorize_memory_tool(
            "remember_information",
            "Please remember that my project code is ORBIT-7391.",
            {"content": "My project code is ORBIT-7391."},
        )
        self.assertTrue(allowed)

    def test_blocks_save_without_explicit_intent(self):
        allowed, reason = authorize_memory_tool(
            "remember_information",
            "My project code is ORBIT-7391.",
            {"content": "My project code is ORBIT-7391."},
        )
        self.assertFalse(allowed)
        self.assertIn("explicit request", reason)

    def test_allows_explicit_update_request(self):
        allowed, _ = authorize_memory_tool(
            "update_memory",
            "Please update memory 3 with the corrected project name.",
            {"memory_id": 3, "content": "Project name: Northstar."},
        )
        self.assertTrue(allowed)

    def test_blocks_update_without_explicit_intent(self):
        allowed, _ = authorize_memory_tool(
            "update_memory",
            "The project name is now Northstar.",
            {"memory_id": 3, "content": "Project name: Northstar."},
        )
        self.assertFalse(allowed)

    def test_allows_explicit_forget_request(self):
        allowed, _ = authorize_memory_tool(
            "forget_memory",
            "Please forget memory 3.",
            {"memory_id": 3},
        )
        self.assertTrue(allowed)

    def test_blocks_delete_without_explicit_intent(self):
        allowed, _ = authorize_memory_tool(
            "forget_memory",
            "Memory 3 is outdated.",
            {"memory_id": 3},
        )
        self.assertFalse(allowed)

    def test_blocks_negated_save_intent(self):
        allowed, _ = authorize_memory_tool(
            "remember_information",
            "Do not remember this temporary code.",
            {"content": "Temporary code: ORBIT-7391."},
        )
        self.assertFalse(allowed)

    def test_blocks_update_when_target_id_does_not_match(self):
        allowed, reason = authorize_memory_tool(
            "update_memory",
            "Please update memory 3 with the corrected name.",
            {"memory_id": 4, "content": "Corrected name."},
        )
        self.assertFalse(allowed)
        self.assertIn("same memory ID", reason)

    def test_blocks_delete_when_target_id_is_not_explicit(self):
        allowed, _ = authorize_memory_tool(
            "forget_memory",
            "Please delete the outdated project memory.",
            {"memory_id": 3},
        )
        self.assertFalse(allowed)

    def test_allows_read_only_memory_search(self):
        allowed, _ = authorize_memory_tool(
            "search_memories", "What do you remember about my project?", {"query": "project", "limit": 5}
        )
        self.assertTrue(allowed)

    def test_blocks_password_content(self):
        allowed, reason = authorize_memory_tool(
            "remember_information",
            "Remember this password.",
            {"content": "My password is hunter2."},
        )
        self.assertFalse(allowed)
        self.assertIn("credential or secret", reason)

    def test_blocks_api_key_pattern(self):
        allowed, _ = authorize_memory_tool(
            "remember_information",
            "Save this for later.",
            {"content": "Token: sk-abcdefghijklmnopqrstuvwxyz123456"},
        )
        self.assertFalse(allowed)

    def test_blocks_private_key_header(self):
        allowed, _ = authorize_memory_tool(
            "update_memory",
            "Please update memory 2 with this value.",
            {"memory_id": 2, "content": "-----BEGIN PRIVATE KEY-----"},
        )
        self.assertFalse(allowed)


if __name__ == "__main__":
    unittest.main()
