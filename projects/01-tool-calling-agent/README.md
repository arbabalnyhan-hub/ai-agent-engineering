# Project 01 — Tool-Calling AI Agent

**Status:** Planned

## Objective

Build a Python agent that can choose from a bounded set of registered tools, construct validated arguments, request execution, and interpret tool results.

## Learning outcomes

- Define a tool contract with a name, description, and input schema.
- Separate model decision-making from tool execution.
- Validate arguments before invoking a tool.
- Handle unknown tools, malformed arguments, timeouts, and tool errors.
- Record tool calls for inspection and testing.

## Planned architecture

User request → agent loop → model decision → tool registry → schema validation → tool executor → result → agent loop → final response.

The model must not gain arbitrary execution access. The initial implementation will use a small allow-listed set of deterministic local tools.

## Planned chapters

1. Requirements and threat model
2. Architecture and tool contracts
3. Python environment and project structure
4. Tool registry implementation
5. Argument validation and execution
6. Model integration and agent loop
7. Error handling and execution limits
8. Tests and evaluation
9. Logging, security, and limitations
10. Reproducible end-to-end build

Implementation and verification evidence will be added as the project is developed.
