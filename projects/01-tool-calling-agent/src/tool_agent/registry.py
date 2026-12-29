"""Allow-listed tool registry with strict argument validation."""
from dataclasses import dataclass
from typing import Any, Callable

class ToolError(Exception):
    """Base class for tool errors."""

class UnknownToolError(ToolError):
    """Raised when a requested tool is not registered."""

class InvalidArgumentsError(ToolError):
    """Raised when arguments do not match a tool contract."""

@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., Any]

class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if not tool.name or not tool.name.replace("_", "").isalnum():
            raise ValueError("Tool names may contain only letters, numbers, underscores.")
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")
        self._tools[tool.name] = tool

    def schemas(self) -> list[dict[str, Any]]:
        return [
            {"type": "function", "function": {
                "name": t.name, "description": t.description,
                "parameters": t.parameters
            }}
            for t in self._tools.values()
        ]

    def execute(self, name: str, arguments: Any) -> Any:
        tool = self._tools.get(name)
        if tool is None:
            raise UnknownToolError(f"Tool is not allow-listed: {name}")
        if not isinstance(arguments, dict):
            raise InvalidArgumentsError("Arguments must be a JSON object.")

        props = tool.parameters.get("properties", {})
        required = tool.parameters.get("required", [])
        missing = [k for k in required if k not in arguments]
        extra = [k for k in arguments if k not in props]
        if missing:
            raise InvalidArgumentsError("Missing required argument(s): " + ", ".join(missing))
        if extra:
            raise InvalidArgumentsError("Unexpected argument(s): " + ", ".join(extra))

        validators = {
            "string": lambda v: isinstance(v, str),
            "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
            "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
            "boolean": lambda v: isinstance(v, bool),
        }
        for key, value in arguments.items():
            expected = props[key].get("type")
            check = validators.get(expected)
            if check and not check(value):
                raise InvalidArgumentsError(f"Argument '{key}' must be type '{expected}'.")

        try:
            return tool.handler(**arguments)
        except ToolError:
            raise
        except Exception as exc:
            raise ToolError(f"Tool '{name}' failed: {exc}") from exc
