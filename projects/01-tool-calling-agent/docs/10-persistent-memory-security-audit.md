# Persistent-Memory Security Audit

**Project:** Project 01 — Tool-Calling AI Agent  
**Audit scope:** Persistent-memory tool authorization and credential-pattern screening  
**Implementation:** `src/tool_agent/memory_policy.py`, enforced by `src/tool_agent/agent.py`  
**Status:** Local automated and manual CLI verification completed for the documented scenarios; CI verification of the latest audit update is pending.

## 1. Executive summary

The original persistent-memory implementation relied primarily on the model's system instructions to decide when to save, update, or delete memories. Model instructions are not an enforceable authorization boundary: a model may misunderstand a request or propose a tool call that does not reflect the user's intent.

A deterministic Python policy gate was therefore added to the agent's tool-execution path. For the four persistent-memory tools, the agent checks the current user message and proposed arguments before dispatching the tool to the registry.

The implemented controls:
- permit read-only memory search;
- require recognizable explicit intent in the current user message for save, update, and delete operations;
- reject several common negated memory instructions;
- require the user message to identify the same numeric memory ID targeted by update or delete;
- reject content matching a set of credential and private-key patterns.

Local verification reported **56 passed, 7 subtests passed** for the full test suite. The focused agent integration suite reported **3 passed**. These are developer-workstation results, not a claim of a successful CI run for this audit commit.

## 2. Scope and assets

In scope:
- local SQLite persistent-memory records;
- the `remember_information`, `search_memories`, `update_memory`, and `forget_memory` tools;
- authorization checks between model-proposed tool calls and local tool execution;
- automated tests for policy decisions and agent-level enforcement.

Out of scope:
- encryption at rest and operating-system account security;
- Anthropic API authentication or provider-side security;
- general authorization for non-memory tools;
- multi-user access control;
- production deployment, monitoring, and incident response.

## 3. Threat model

| Threat | Example | Implemented mitigation |
|---|---|---|
| Model initiates an unsolicited write | Model attempts to save a fact when the user only stated it | Current-turn intent check blocks writes without a matching request phrase |
| Negated intent is misread | User says “Do not remember this” | Common negation patterns are checked before allowing a write |
| Wrong record is modified | Model proposes updating memory 4 when user asked to update memory 3 | Update/delete require matching explicit numeric memory ID |
| Credential is persisted | Proposed memory contains a password, token, API-key-like string, or private-key header | Pattern-based screening rejects selected credential indicators |
| Model chooses a memory tool unnecessarily | Model calls a memory tool without a relevant request | Python gate runs before registry execution; read-only search is currently allowed |

## 4. Enforcement design

The enforcement path is:

`User message → model-proposed tool call → memory policy gate → tool registry → memory handler → SQLite`

The gate is implemented in `authorize_memory_tool()` in `src/tool_agent/memory_policy.py`. The agent invokes it in `src/tool_agent/agent.py` before calling `ToolRegistry.execute()` for the four memory tools.

A denied operation is returned to the model as a tool error result. The memory handler is not called for that denied operation.

### Operation rules

| Operation | Current rule |
|---|---|
| `search_memories` | Allowed as read-only |
| `remember_information` | Requires a recognized save/remember/store intent in the current user message and passes credential-pattern screening |
| `update_memory` | Requires a recognized update intent, matching explicit memory ID, and content that passes credential-pattern screening |
| `forget_memory` | Requires a recognized forget/delete intent and matching explicit memory ID |

## 5. Credential screening

The current implementation rejects content matching indicators for:
- password, passphrase, secret, API key, access token, refresh token, private key, and client secret terminology;
- selected API-key/token formats, including patterns resembling `sk-`, GitHub token prefixes, and AWS access key IDs;
- selected PEM private-key header formats.

This is a deny-list based on regular expressions. It is a useful guard against common accidental disclosures, but it is **not comprehensive secret detection**. It can miss unknown formats, encoded or transformed secrets, and credentials that do not match the patterns. It may also reject harmless text containing a sensitive keyword. It must not be described as a guarantee that credentials cannot be stored.

## 6. Automated verification

### Policy unit tests

`tests/test_memory_policy.py` covers:
- explicit save, update, and forget requests;
- writes without explicit intent;
- negated save intent;
- update/delete target-ID mismatch or omission;
- read-only search;
- password terminology, API-key-like values, and private-key headers.

### Agent integration tests

`tests/test_memory_agent_policy.py` uses a fake model and temporary SQLite database to verify enforcement at the agent execution boundary:

| Scenario | Expected and observed result |
|---|---|
| Model proposes a save when the user did not explicitly ask to save | Blocked; no record created |
| User explicitly asks to remember information | Allowed; one record created |
| User explicitly asks to remember a password | Blocked; no record created |

### Reported local results

- Full suite: **56 passed, 7 subtests passed**.
- Focused agent integration suite: **3 passed**.
- Test execution used the project's virtual environment and fake model/temporary database for these tests; no live Anthropic API call is required by these tests.

The results above were reported from the developer workstation. CI status for the commit containing this audit document must be checked independently.

## 7. Residual risks and limitations

1. **Natural-language intent parsing is heuristic.** The policy uses keyword and regular-expression matching, not a formal consent protocol. It can produce false positives and false negatives. A user could express consent in wording not currently recognized, or an unrelated phrase could contain a matching keyword.
2. **Negation handling is incomplete.** The current patterns catch common direct negations, not every possible sentence structure or language.
3. **Credential detection is incomplete.** Pattern matching cannot identify every secret or credential and is not a substitute for secret-management controls.
4. **Read access is permissive.** Memory search is allowed as a read-only operation without an additional explicit consent check. Applications with stricter privacy requirements should add a read policy.
5. **No separate confirmation UI exists.** Update and delete rely on current-turn language plus a matching numeric ID. There is no independent confirmation dialog or second-factor approval.
6. **No persistent security audit log exists.** The current implementation does not provide a tamper-resistant record of authorization decisions.
7. **SQLite is not encrypted.** Local database access is governed by the host operating system and file permissions. Sensitive information should not be stored.
8. **The control protects the current application path.** Direct database edits or other code paths that bypass `Agent.run()` are outside this gate.

## 8. Recommended follow-up work

- Replace keyword-based authorization with explicit structured consent/approval state supplied by the application UI or command interface.
- Add a stricter configurable policy for memory reads.
- Add a dedicated confirmation step for update and delete.
- Expand tests with adversarial paraphrases, negation variants, multilingual requests, and prompt-injection-like tool proposals.
- Add structured security-event logging that excludes memory contents and secrets.
- Consider a supported secret-scanning library or stronger credential classification, while retaining a clear warning that detection is not perfect.
- Evaluate encryption and backup/restore controls before handling sensitive user data.

## 9. Audit conclusion

The project now has an application-level policy check between model-proposed persistent-memory tool calls and local tool execution. The tested scenarios show that the current implementation blocks unsolicited writes and selected credential-like content, permits explicit saves, and checks update/delete target IDs.

This is a **baseline local safety control**, not a complete security system and not a production-readiness certification. The residual risks in this report remain open engineering work.
