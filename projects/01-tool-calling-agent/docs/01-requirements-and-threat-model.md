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
| FR-06 | Return tool results to the model using the provider adapter's protocol. |
| FR-07 | Stop after a configurable maximum number of tool rounds. |
| FR-08 | Support deterministic tests using a fake model. |
| FR-09 | Keep provider-specific request and response translation outside the agent loop. |
| FR-10 | Use Claude through Anthropic's Messages API for this project. |

## 4. Non-functional requirements

- Python 3.11 or newer.
- Anthropic Python SDK for the Claude adapter.
- Separation between model adapter, agent loop, registry, and tool handlers.
- No secrets committed to the repository.
- Tests must not require a live model or incur API charges.
- Keep all tools explicitly allow-listed and bounded.

## 5. Trust boundaries and threat model

### Assets to protect

- Local machine and files.
- API credentials and environment variables.
- External services reachable from the host.
- Integrity of application state.
- User trust in reported tool outcomes.

### Threat assumptions

- User requests may be ambiguous or adversarial.
- Model-generated tool names and arguments are untrusted input.
- A model may hallucinate a tool, omit a parameter, add an unexpected parameter, or request an inappropriate action.
- Tool handlers may fail.
- A model response claiming an action succeeded is not evidence that the action ran.
- API credentials may be accidentally exposed through logs, commits, or terminal history.

### Initial mitigations

1. Expose only explicitly registered tools.
2. Validate arguments at the registry boundary.
3. Reject unknown tools and unexpected arguments.
4. Keep the first tool set low-risk and deterministic.
5. Limit the number of tool rounds.
6. Keep provider communication behind an adapter.
7. Read credentials from environment variables.
8. Test invalid requests without invoking a real model.
9. Do not add arbitrary shell, filesystem, or network tools to this project.

### Explicit non-goals for version 0.2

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
- The test suite passes without a live model.
- The Claude adapter correctly translates text, tool-use blocks, and tool results.

Live API integration is a separate verification step and must be recorded only after a real request succeeds.

## 7. Architecture preview

    User
      |
      v
    Provider-independent agent loop
      |
      v
    Claude adapter <----> Anthropic Messages API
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
    Tool result returned to Claude

## 8. Implementation status

The codebase includes a provider-independent agent loop and a Claude adapter. Local test execution and live Claude API integration have not yet been verified. This chapter records design requirements and does not claim runtime verification.

## References

- Anthropic Messages API: https://docs.anthropic.com/en/api/messages
- Anthropic tool use: https://docs.anthropic.com/en/docs/agents-and-tools/tool-use/overview
- Anthropic Python SDK: https://github.com/anthropics/anthropic-sdk-python
- Python unittest: https://docs.python.org/3/library/unittest.html
