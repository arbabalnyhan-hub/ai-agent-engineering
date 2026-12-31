"""Deterministic, low-risk tools exposed by the first agent."""
from datetime import datetime, timezone

from .registry import Tool, ToolRegistry


def add_numbers(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b


def subtract_numbers(a: float, b: float) -> float:
    """Subtract the second number from the first."""
    return a - b


def multiply_numbers(a: float, b: float) -> float:
    """Return the product of two numbers."""
    return a * b


def divide_numbers(a: float, b: float) -> float:
    """Divide the first number by the second; reject division by zero."""
    if b == 0:
        raise ValueError("Division by zero is not allowed.")
    return a / b


def get_utc_time() -> str:
    """Return the current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()


def _number_schema(description_a: str, description_b: str) -> dict:
    return {
        "type": "object",
        "properties": {
            "a": {"type": "number", "description": description_a},
            "b": {"type": "number", "description": description_b},
        },
        "required": ["a", "b"],
        "additionalProperties": False,
    }


def build_registry() -> ToolRegistry:
    registry = ToolRegistry()
    arithmetic_tools = [
        (
            "add_numbers",
            "Add two numbers and return their sum.",
            add_numbers,
            "First number.",
            "Second number.",
        ),
        (
            "subtract_numbers",
            "Subtract the second number from the first.",
            subtract_numbers,
            "Number to subtract from.",
            "Number to subtract.",
        ),
        (
            "multiply_numbers",
            "Multiply two numbers and return their product.",
            multiply_numbers,
            "First factor.",
            "Second factor.",
        ),
        (
            "divide_numbers",
            "Divide the first number by the second. Division by zero is rejected.",
            divide_numbers,
            "Dividend.",
            "Divisor; must not be zero.",
        ),
    ]

    for name, description, handler, desc_a, desc_b in arithmetic_tools:
        registry.register(
            Tool(
                name=name,
                description=description,
                parameters=_number_schema(desc_a, desc_b),
                handler=handler,
            )
        )

    registry.register(
        Tool(
            name="get_utc_time",
            description="Get the current UTC date and time.",
            parameters={
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
            handler=get_utc_time,
        )
    )
    return registry
