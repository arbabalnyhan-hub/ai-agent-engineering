# Project 01 — Tool-Calling AI Agent

**Status:** Automated CI tests pass on the development branch. Live API integration is being validated locally; production readiness has not been established.

## Objective

Build a Python agent that selects from a bounded set of registered tools, submits structured arguments, executes only permitted operations, and returns tool results to Claude.

## Architecture

User input → provider-independent agent loop → Claude adapter → Anthropic Messages API → proposed tool use → local allow-list registry → argument validation → tool execution → tool result → Claude → final response.

Claude proposes tool calls. The Python registry enforces the boundary: unknown tools, missing arguments, extra arguments, and invalid primitive types are rejected.

## Requirements

- Python 3.11 or newer
- An Anthropic API key with API access and sufficient account credit
- Internet access to the Anthropic API

## Setup (Windows PowerShell)

Open PowerShell and change to this project directory:

    cd F:\AI-Agent-Engineering\projects\01-tool-calling-agent

Create and activate a virtual environment:

    py -3.14 -m venv .venv
    .\.venv\Scripts\Activate.ps1

Install the project and development tools:

    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

Set your API key for the current PowerShell session:

    $env:ANTHROPIC_API_KEY = "your-real-api-key"

Optionally select a model:

    $env:ANTHROPIC_MODEL = "claude-sonnet-5-6"

Do not commit your API key or put it in source code. The example environment file is a template only; the application reads the environment variables directly.

Run the agent:

    python -m tool_agent.main

Try:

    What is 19 plus 23?

Exit with:

    exit

## Run tests (no API call required)

    python -m pytest -q

The tests use a fake model and mocked Anthropic client. They do not require an API key and do not incur API charges.

## Security boundary

The initial agent exposes five low-risk tools: addition, subtraction, multiplication, division, and UTC time lookup. It does not provide shell, filesystem, browser, or arbitrary Python execution. Tool names and arguments are checked by the local registry before handlers are called.

Treat tool descriptions and model outputs as untrusted. The local registry, not Claude, decides which functions can execute.

## Current limitations

- Primitive argument checks are not a complete JSON Schema validator.
- Conversation history is retained in memory across user turns within the same running session, with a configurable turn limit. It is cleared when the process exits or when reset_conversation() is called; no durable cross-session memory is implemented.
- There is no authentication, approval UI, rate limiter, persistent audit log, or production deployment layer.
- The live Claude API path requires a successful end-to-end run with an active model ID and valid account billing.
- API use may incur charges under the user's Anthropic account.

## Session conversation memory\n\nThe agent retains prior user and assistant messages within the current process, so follow-up questions can use earlier context. History is bounded by max_history_turns (default: 10) and can be cleared programmatically with Agent.reset_conversation(). This is session memory only: restarting the CLI clears it. It does not write conversation content to disk.\n\n## Chapter sequence

1. Requirements and threat model
2. Architecture and tool contracts
3. Python environment and project structure
4. Tool registry implementation
5. Argument validation and execution
6. Claude integration and agent loop
7. Error handling and execution limits
8. Tests and evaluation
9. Logging, security, and limitations
10. Reproducible end-to-end build

Chapter 01: docs/01-requirements-and-threat-model.md
