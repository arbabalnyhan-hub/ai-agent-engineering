import unittest

from tool_agent.registry import ToolError
from tool_agent.tools import build_registry, divide_numbers


class BuiltInToolTests(unittest.TestCase):
    def setUp(self):
        self.registry = build_registry()

    def test_registers_expected_tool_set(self):
        names = {item["function"]["name"] for item in self.registry.schemas()}
        self.assertEqual(
            names,
            {
                "add_numbers",
                "subtract_numbers",
                "multiply_numbers",
                "divide_numbers",
                "get_utc_time",
            },
        )

    def test_addition(self):
        self.assertEqual(
            self.registry.execute("add_numbers", {"a": 12, "b": 30}), 42
        )

    def test_subtraction(self):
        self.assertEqual(
            self.registry.execute("subtract_numbers", {"a": 12, "b": 30}), -18
        )

    def test_multiplication(self):
        self.assertEqual(
            self.registry.execute("multiply_numbers", {"a": 12, "b": 30}), 360
        )

    def test_division(self):
        self.assertEqual(
            self.registry.execute("divide_numbers", {"a": 30, "b": 12}), 2.5
        )

    def test_division_by_zero_returns_tool_error(self):
        with self.assertRaisesRegex(ToolError, "Division by zero"):
            self.registry.execute("divide_numbers", {"a": 30, "b": 0})

    def test_utc_time_is_iso_8601(self):
        result = self.registry.execute("get_utc_time", {})
        self.assertTrue(result.endswith("+00:00"))
        self.assertIn("T", result)

    def test_direct_division_function_rejects_zero(self):
        with self.assertRaisesRegex(ValueError, "Division by zero"):
            divide_numbers(1, 0)


if __name__ == "__main__":
    unittest.main()
