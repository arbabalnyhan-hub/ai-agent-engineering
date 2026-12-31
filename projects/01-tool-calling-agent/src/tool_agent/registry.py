"""Allow-listed tool registry with strict argument validation."""
import math
from dataclasses import dataclass
from typing import Any, Callable


class ToolError(Exception):
    """Base class for tool execution and validation errors."""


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
            raise ValueError(
                "Tool names may contain only letters, numbers, and underscores."
            )
        if tool.name in self._tools:
            raise ValueError(f"Tool already registered: {tool.name}")
        if not callable(tool.handler):
            raise ValueError("Tool handler must be callable.")
        if tool.parameters.get("type") != "object":
            raise ValueError("Tool parameters must use a JSON object schema.")
        if not isinstance(tool.parameters.get("properties", {}), dict):
            raise ValueError("Tool schema properties must be an object.")
        if not isinstance(tool.parameters.get("required", []), list):
            raise ValueError("Tool schema required must be a list.")
        self._tools[tool.name] = tool

    def schemas(self) -> list[dict[str, Any]]:
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                },
            }
            for tool in self._tools.values()
        ]

    def execute(self, name: str, arguments: Any) -> Any:
        tool = self._tools.get(name)
        if tool is None:
            raise UnknownToolError(f"Tool is not allow-listed: {name}")
        if not isinstance(arguments, dict):
            raise InvalidArgumentsError("Arguments must be a JSON object.")

        properties = tool.parameters.get("properties", {})
        required = tool.parameters.get("required", [])
        missing = [key for key in required if key not in arguments]
        extra = [key for key in arguments if key not in properties]
        if missing:
            raise InvalidArgumentsError(
                "Missing required argument(s): " + ", ".join(missing)
            )
        if extra:
            raise InvalidArgumentsError(
                "Unexpected argument(s): " + ", ".join(extra)
            )

        validators = {
            "string": lambda value: isinstance(value, str),
            "integer": lambda value: isinstance(value, int)
            and not isinstance(value, bool),
            "number": lambda value: isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value),
            "boolean": lambda value: isinstance(value, bool),
        }
        for key, value in arguments.items():
            expected = properties[key].get("type")
            check = validators.get(expected)
            if check is None:
                raise InvalidArgumentsError(
                    f"Tool schema uses unsupported type '{expected}' for '{key}'."
                )
            if not check(value):
                raise InvalidArgumentsError(
                    f"Argument '{key}' must be a finite value of type '{expected}'."
                )

        try:
            return tool.handler(**arguments)
        except ToolError:
            raise
        except Exception as exc:
            raise ToolError(f"Tool '{name}' failed: {exc}") from exc
