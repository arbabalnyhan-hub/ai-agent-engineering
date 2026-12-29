"""Harmless deterministic tools for the first agent."""
from datetime import datetime, timezone
from .registry import Tool, ToolRegistry

def add_numbers(a: float, b: float) -> float:
    """Return the sum of two numbers."""
    return a + b

def get_utc_time() -> str:
    """Return the current UTC time in ISO 8601 format."""
    return datetime.now(timezone.utc).isoformat()

def build_registry() -> ToolRegistry:
    registry = ToolRegistry()
    registry.register(Tool(
        name="add_numbers",
        description="Add two numbers and return their sum.",
        parameters={
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "First number."},
                "b": {"type": "number", "description": "Second number."}
            },
            "required": ["a", "b"]
        },
        handler=add_numbers
    ))
    registry.register(Tool(
        name="get_utc_time",
        description="Get the current UTC date and time.",
        parameters={"type": "object", "properties": {}, "required": []},
        handler=get_utc_time
    ))
    return registry
