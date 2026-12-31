import math
import unittest

from tool_agent.registry import (
    InvalidArgumentsError,
    Tool,
    ToolRegistry,
    UnknownToolError,
)


class ToolRegistryTests(unittest.TestCase):
    def setUp(self):
        self.registry = ToolRegistry()
        self.registry.register(
            Tool(
                name="add",
                description="Add two integers.",
                parameters={
                    "type": "object",
                    "properties": {
                        "a": {"type": "integer"},
                        "b": {"type": "integer"},
                    },
                    "required": ["a", "b"],
                    "additionalProperties": False,
                },
                handler=lambda a, b: a + b,
            )
        )

    def test_executes_registered_tool(self):
        self.assertEqual(self.registry.execute("add", {"a": 2, "b": 3}), 5)

    def test_rejects_unknown_tool(self):
        with self.assertRaises(UnknownToolError):
            self.registry.execute("not_allowed", {})

    def test_rejects_missing_argument(self):
        with self.assertRaises(InvalidArgumentsError):
            self.registry.execute("add", {"a": 2})

    def test_rejects_extra_argument(self):
        with self.assertRaises(InvalidArgumentsError):
            self.registry.execute("add", {"a": 2, "b": 3, "admin": True})

    def test_rejects_bool_as_integer(self):
        with self.assertRaises(InvalidArgumentsError):
            self.registry.execute("add", {"a": True, "b": 3})

    def test_rejects_non_object_arguments(self):
        with self.assertRaises(InvalidArgumentsError):
            self.registry.execute("add", ["2", "3"])

    def test_rejects_non_finite_number(self):
        registry = ToolRegistry()
        registry.register(
            Tool(
                name="accept_number",
                description="Accept one finite number.",
                parameters={
                    "type": "object",
                    "properties": {"value": {"type": "number"}},
                    "required": ["value"],
                },
                handler=lambda value: value,
            )
        )
        for invalid in (math.nan, math.inf, -math.inf):
            with self.subTest(value=invalid):
                with self.assertRaises(InvalidArgumentsError):
                    registry.execute("accept_number", {"value": invalid})

    def test_rejects_unsupported_schema_type(self):
        registry = ToolRegistry()
        registry.register(
            Tool(
                name="unsupported",
                description="A deliberately unsupported contract.",
                parameters={
                    "type": "object",
                    "properties": {"value": {"type": "array"}},
                    "required": ["value"],
                },
                handler=lambda value: value,
            )
        )
        with self.assertRaises(InvalidArgumentsError):
            registry.execute("unsupported", {"value": [1, 2]})


if __name__ == "__main__":
    unittest.main()
