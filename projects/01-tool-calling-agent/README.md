# Project 01 — Tool-Calling AI Agent

**Status:** Initial implementation scaffold; live model integration still requires runtime verification.

## Objective

Build a Python agent that selects from a bounded set of registered tools, submits structured arguments, executes only permitted operations, and returns tool results to the model.

## Architecture

User input → agent loop → Ollama model → proposed tool call → allow-list registry → argument validation → tool execution → tool result → model → final response.

The model proposes tool calls. The Python registry enforces the boundary: unknown tools, missing arguments, extra arguments, and invalid primitive types are rejected.

## Requirements

- Python 3.11 or newer
- Ollama installed and running locally
- A tool-calling model available in Ollama (default: qwen3:4b)

## Setup (Windows PowerShell)

From this directory:

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip

Set the local model settings if you want to override defaults:

    $env:OLLAMA_HOST = "http://127.0.0.1:11434"
    $env:OLLAMA_MODEL = "qwen3:4b"

Pull a model that supports tool calling:

    ollama pull qwen3:4b

Run the agent:

    $env:PYTHONPATH = "src"
    python -m tool_agent.main

Try: What is 19 plus 23? or What time is it in UTC?
Exit with: exit

## Run tests (no model required)

    $env:PYTHONPATH = "src"
    python -m unittest discover -s tests -v

The tests use a fake model to validate the agent loop and registry without Ollama or network access.

## Security boundary

The initial agent exposes only two harmless tools: arithmetic addition and UTC time lookup. It does not provide shell, filesystem, browser, or arbitrary Python execution. Tool names and arguments are checked by the registry before handlers are called.

## Current limitations

- Argument validation supports the primitive JSON types used in this version; it is not a complete JSON Schema validator.
- There is no persistent conversation history, authentication, approval UI, or production deployment layer yet.
- The Ollama HTTP adapter and a real model must be exercised on a configured machine before claiming end-to-end model verification.

## Chapter sequence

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

Chapter 01: docs/01-requirements-and-threat-model.md
