# Chapter 01 — Requirements and Threat Model

**Project:** Tool-Calling AI Agent  
**Status:** Design baseline

## 1. Problem statement

A language model can interpret a request and propose a function call, but model output is not trusted executable authority. The application needs a controlled mechanism to expose selected capabilities, validate proposed arguments, execute permitted functions, and return results to the model.

The engineering problem is not merely calling a function. It is establishing a boundary between probabilistic model output and deterministic application code.

## 2. Learning objectives

By the end of this project, a reader should be able to:

- Explain the model/tool/application control flow.
- Register tools using explicit names, descriptions, and parameter schemas.
- Validate tool requests before execution.
- Reject unknown tools and malformed arguments.
- Handle tool results and errors in a bounded agent loop.
- Test the control layer without calling a live model.

## 3. Functional requirements

| ID | Requirement |
|---|---|
| FR-01 | Accept a non-empty user request. |
| FR-02 | Send the request and registered tool schemas to a model adapter. |
| FR-03 | Accept a model response containing either text or tool calls. |
| FR-04 | Execute only tools present in the local registry. |
| FR-05 | Validate required, unexpected, and primitive-typed arguments. |
| FR-06 | Return tool results to the model using the tool-message protocol. |
| FR-07 | Stop after a configurable maximum number of tool rounds. |
| FR-08 | Support deterministic tests using a fake model. |

## 4. Non-functional requirements

- Python 3.11 or newer.
- No mandatory third-party runtime dependency in the core.
- Local model inference for the initial live adapter.
- Separation between model adapter, agent loop, registry, and tool handlers.
- No secrets committed to the repository.
- Tests must not require a running model.

## 5. Trust boundaries and threat model

### Assets to protect

- Local machine and files.
- Credentials and environment variables.
- External services reachable from the host.
- Integrity of application state.
- User trust in reported tool outcomes.

### Threat assumptions

- User requests may be ambiguous or adversarial.
- Model-generated tool names and arguments are untrusted input.
- A model may hallucinate a tool, omit a parameter, add an unexpected parameter, or request an inappropriate action.
- Tool handlers may fail.
- A model response claiming an action succeeded is not evidence that the action ran.

### Initial mitigations

1. Expose only explicitly registered tools.
2. Validate arguments at the registry boundary.
3. Reject unknown tools and unexpected arguments.
4. Keep the first tool set harmless and deterministic.
5. Limit the number of tool rounds.
6. Keep model communication behind an adapter.
7. Test invalid requests without invoking a real model.

### Explicit non-goals for version 0.1

- Arbitrary shell commands.
- Arbitrary Python execution.
- Unrestricted filesystem access.
- Browser automation.
- Production credentials or external write operations.
- Multi-agent delegation.

## 6. Acceptance criteria

The initial baseline is acceptable when:

- A fake model can request a registered tool.
- The registry validates and executes a valid request.
- Unknown tools are rejected.
- Missing and unexpected arguments are rejected.
- Invalid primitive types are rejected.
- The agent returns the model's final response after tool execution.
- The maximum tool-round limit is enforced.
- The full test suite passes without a live model.

A separate integration check is required to verify real Ollama inference and tool-call behavior.

## 7. Architecture preview

    User
     |
     v
    Agent loop <------> Model adapter <------> Ollama
     |
     v
    Tool registry
     |
     +--> Name allow-list
     |
     +--> Argument validation
     |
     v
    Approved handler
     |
     v
    Tool result returned to model

## 8. Implementation status

This chapter defines the baseline requirements and security boundaries. It does not claim that live Ollama integration has been verified. Test and runtime evidence will be recorded after execution on a configured machine.

## References

- Ollama tool calling: https://docs.ollama.com/capabilities/tool-calling
- Ollama chat API: https://docs.ollama.com/api/chat
- Python unittest: https://docs.python.org/3/library/unittest.html
