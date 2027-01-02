# Project 01 — Tool-Calling AI Agent

**Development status:** The local automated test suite has passed 56 tests and 7 subtests, as reported from the developer workstation. The focused persistent-memory agent integration suite has passed 3 tests locally. CI verification for the security-audit documentation commit must be checked separately. Live API use has been demonstrated locally; production readiness has not been established.

## Objective

Build a Python agent that selects from a bounded set of registered tools, submits structured arguments, executes only permitted operations, and returns tool results to Claude.

## Architecture

User input → provider-independent agent loop → Claude adapter → Anthropic Messages API → proposed tool use → local allow-list registry → argument validation → tool execution → tool result → Claude → final response.

Claude proposes tool calls. The Python registry enforces the execution boundary: unknown tools, missing arguments, extra arguments, and invalid primitive types are rejected.

## Requirements

- Python 3.11 or newer
- An Anthropic API key with API access and sufficient account credit
- Internet access to the Anthropic API

## Setup (Windows PowerShell)

From the repository root, enter the project directory:

    cd E:\AI-Agent-Engineering\ai-agent-engineering\projects\01-tool-calling-agent

Create and activate a virtual environment:

    py -3.14 -m venv .venv
    .\.venv\Scripts\Activate.ps1

Install the project and development tools:

    python -m pip install --upgrade pip
    python -m pip install -e ".[dev]"

Set your API key for the current PowerShell session:

    $env:ANTHROPIC_API_KEY = "your-real-api-key"

Optionally select the model:

    $env:ANTHROPIC_MODEL = "claude-sonnet-5-6"

Do not commit your API key or put it in source code. The application reads the environment variables directly.

Run the agent:

    python -m tool_agent.main

Try:

    What is 19 plus 23?

Exit with:

    exit

## Run tests (no API call required)

    python -m pytest -q

The automated tests use a fake model and mocked Anthropic client. They do not require an API key and do not incur API charges.

## Security boundary

The initial agent exposes a bounded set of low-risk tools: addition, subtraction, multiplication, division, and UTC time lookup. It does not provide shell, filesystem, browser, or arbitrary Python execution. Tool names and arguments are checked by the local registry before handlers are called.

Treat tool descriptions and model outputs as untrusted. The local registry, not Claude, decides which functions can execute.

## Conversation memory

### Session memory

The agent retains prior user and assistant messages in memory while the process is running. History is bounded by `max_history_turns` (default: 10) and can be cleared with `Agent.reset_conversation()`. Restarting the CLI clears this history. It is not durable storage.

### Persistent memory

A local SQLite-backed memory store is now integrated into the CLI. The agent has four allow-listed memory tools:

- `remember_information`: save information only after an explicit user request.
- `search_memories`: retrieve saved information when relevant.
- `update_memory`: change a saved record after an explicit request.
- `forget_memory`: delete a saved record after an explicit request.

The database defaults to `.data/memories.sqlite3` inside this project directory. Set `TOOL_AGENT_MEMORY_DB` to choose another location. The `.data/` directory and SQLite database files are ignored by Git and should not be committed.

This is local persistence, not encrypted storage. Do not save passwords, API keys, access tokens, or other credentials. The agent's system instructions require explicit user intent for saving, updating, and deleting memories. Session history and persistent memory are separate features.

## Persistent-memory security audit

The application-level memory authorization gate, its tests, threat model, verification evidence, and residual risks are documented in [`docs/10-persistent-memory-security-audit.md`](docs/10-persistent-memory-security-audit.md). This is a baseline local safety control, not a production security certification.

## Current limitations

- Primitive argument checks are not a complete JSON Schema validator.
- Session conversation history is not retained after process exit; explicitly saved SQLite memories do persist.
- The SQLite database is stored locally but is not encrypted. Keep the database file protected by the operating-system account and do not store secrets in it.
- There is no authentication, approval UI, rate limiter, persistent audit log, or production deployment layer.
- Live API operation depends on a valid model ID, API key, network access, and available Anthropic account credit.
- API use may incur charges under the user's Anthropic account.

## Chapter sequence

1. Requirements and threat model
2. Architecture and tool contracts
3. Python environment and project structure
4. Tool registry implementation
5. Argument validation and execution
6. Claude integration and agent loop
7. Error handling and execution limits
8. Session conversation memory
9. SQLite persistent memory
10. Tests and evaluation
11. Logging, security, and limitations
12. Reproducible end-to-end build

Chapter 01: `docs/01-requirements-and-threat-model.md`
