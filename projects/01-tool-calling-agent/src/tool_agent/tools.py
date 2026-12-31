"""Deterministic tools exposed by the first agent."""
from datetime import datetime, timezone

from .memory import MemoryStore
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


def build_registry(memory_store: MemoryStore | None = None) -> ToolRegistry:
    registry = ToolRegistry()
    arithmetic_tools = [
        ("add_numbers", "Add two numbers and return their sum.", add_numbers,
         "First number.", "Second number."),
        ("subtract_numbers", "Subtract the second number from the first.",
         subtract_numbers, "Number to subtract from.", "Number to subtract."),
        ("multiply_numbers", "Multiply two numbers and return their product.",
         multiply_numbers, "First factor.", "Second factor."),
        ("divide_numbers", "Divide the first number by the second. Division by zero is rejected.",
         divide_numbers, "Dividend.", "Divisor; must not be zero."),
    ]

    for name, description, handler, desc_a, desc_b in arithmetic_tools:
        registry.register(
            Tool(name, description, _number_schema(desc_a, desc_b), handler)
        )

    registry.register(
        Tool(
            "get_utc_time",
            "Get the current UTC date and time.",
            {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
            get_utc_time,
        )
    )

    if memory_store is not None:
        registry.register(
            Tool(
                "remember_information",
                "Save information only when the user explicitly asks you to remember or save it. Never save secrets, passwords, API keys, or credentials.",
                {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string", "description": "The non-secret information the user explicitly asked to remember."},
                        "tags": {"type": "string", "description": "Optional short comma-separated labels; use an empty string when none are needed."},
                    },
                    "required": ["content", "tags"],
                    "additionalProperties": False,
                },
                lambda content, tags: memory_store.remember(
                    content, [tag.strip() for tag in tags.split(",") if tag.strip()]
                ),
            )
        )
        registry.register(
            Tool(
                "search_memories",
                "Search information the user previously asked you to remember.",
                {
                    "type": "object",
                    "properties": {
                        "query": {"type": "string", "description": "Words to search for."},
                        "limit": {"type": "integer", "description": "Maximum results, from 1 to 20."},
                    },
                    "required": ["query", "limit"],
                    "additionalProperties": False,
                },
                memory_store.search,
            )
        )
        registry.register(
            Tool(
                "update_memory",
                "Update a saved memory when the user explicitly asks to correct or change it.",
                {
                    "type": "object",
                    "properties": {
                        "memory_id": {"type": "integer", "description": "ID of the saved memory."},
                        "content": {"type": "string", "description": "Replacement memory text."},
                    },
                    "required": ["memory_id", "content"],
                    "additionalProperties": False,
                },
                memory_store.update,
            )
        )
        registry.register(
            Tool(
                "forget_memory",
                "Delete a saved memory when the user explicitly asks you to forget or delete it.",
                {
                    "type": "object",
                    "properties": {
                        "memory_id": {"type": "integer", "description": "ID of the saved memory to delete."},
                    },
                    "required": ["memory_id"],
                    "additionalProperties": False,
                },
                memory_store.forget,
            )
        )

    return registry
