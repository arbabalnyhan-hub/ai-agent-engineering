# Persistent-Memory Security Audit

**Project:** Project 01 — Tool-Calling AI Agent  
**Audit scope:** Persistent-memory authorization, explicit approval, and credential-pattern screening  
**Implementation:** `src/tool_agent/memory_policy.py`, enforced by `src/tool_agent/agent.py` and the CLI approval callback in `src/tool_agent/main.py`  
**Status:** Local automated tests and manual CLI scenarios documented below. CI for this report update remains to be verified.

## 1. Executive summary

The original persistent-memory implementation relied primarily on model instructions to decide when to save, update, or delete memories. Model instructions alone are not an enforceable authorization boundary.

The agent now applies two controls before a persistent-memory mutation:

1. A Python policy gate checks the current user message, requested operation, target memory ID, and selected credential-like content patterns.
2. An application-supplied approval callback asks the user to approve the exact mutation. The CLI requires the literal uppercase response `YES`. Missing approval handlers, any other response, or an approval-handler exception fail closed.

Read-only memory search remains allowed without this mutation approval.

The latest local full-suite screenshot reported **65 passed, 7 subtests passed**. Manual CLI evidence also covers save, update, and delete approval and rejection. These are local results, not a claim of a successful CI run for this report update.

## 2. Scope and assets

In scope:
- local SQLite persistent-memory records;
- `remember_information`, `search_memories`, `update_memory`, and `forget_memory`;
- policy checks and explicit approval before mutation;
- automated tests and manual CLI verification.

Out of scope:
- encryption at rest and operating-system account security;
- Anthropic API authentication or provider-side security;
- general authorization for non-memory tools;
- multi-user access control;
- production deployment, monitoring, and incident response.

## 3. Threat model

| Threat | Example | Implemented mitigation |
|---|---|---|
| Model initiates an unsolicited write | Model attempts to save a fact when the user only stated it | Current-turn intent check |
| Negated intent is misread | User says “Do not remember this” | Common negation patterns |
| Wrong record is modified | Model proposes updating memory 4 when the user asked to update memory 3 | Matching explicit numeric memory ID |
| Credential is persisted | Proposed memory contains a password, token, or private-key header | Pattern-based screening of selected indicators |
| Mutation proceeds without user confirmation | Model proposes a valid save/update/delete operation | Application approval callback; CLI requires literal uppercase `YES` |
| Approval mechanism is unavailable or fails | Callback missing, rejects, or raises an exception | Fail-closed behaviour |

## 4. Enforcement design

The enforcement path is:

`User message → model-proposed tool call → intent/content policy → application approval callback → tool registry → memory handler → SQLite`

The intent and content gate is implemented in `authorize_memory_tool()` in `src/tool_agent/memory_policy.py`. The agent invokes it in `src/tool_agent/agent.py` before tool execution. For mutations, the agent then invokes an application-supplied `approve_memory_operation` callback. The CLI implementation in `src/tool_agent/main.py` displays the exact operation and requires uppercase `YES`.

A missing approval handler, a response other than literal `True`, or an exception from the handler denies the mutation. A denied operation is returned as a tool error and the memory handler is not called.

### Operation rules

| Operation | Current rule |
|---|---|
| `search_memories` | Allowed as read-only; no separate approval prompt |
| `remember_information` | Requires recognized current-turn save intent, credential-pattern screening, and explicit application approval |
| `update_memory` | Requires recognized update intent, matching explicit memory ID, content screening, and explicit application approval |
| `forget_memory` | Requires recognized forget/delete intent, matching explicit memory ID, and explicit application approval |

## 5. Credential screening

The current implementation rejects content matching selected indicators for:
- password, passphrase, secret, API key, access token, refresh token, private key, and client secret terminology;
- selected API-key/token formats, including patterns resembling `sk-`, GitHub token prefixes, and AWS access key IDs;
- selected PEM private-key header formats.

This is a deny-list based on regular expressions. It is **not comprehensive secret detection**. It can miss unknown formats, encoded or transformed secrets, and credentials that do not match the patterns. It may also reject harmless text containing a sensitive keyword.

## 6. Automated verification

### Policy and agent tests

The policy and agent integration tests cover explicit and absent intent, negated save intent, mismatched or missing memory IDs, selected credential patterns, and application approval behaviour. Agent integration tests use a fake model and temporary SQLite database; they do not require a live Anthropic API call.

The latest local full-suite screenshot reported:

- **65 passed**
- **7 subtests passed**

The focused agent approval tests reported **3 passed** in a separate targeted run.

### Manual CLI verification

The following scenarios were demonstrated in the running CLI:

| Scenario | Observed result |
|---|---|
| Save a test record with uppercase `YES` | Executed; memory ID 4 created |
| Update memory ID 4 with uppercase `YES` | Executed; content changed to the approved `UPDATED` version |
| Attempt a second update with uppercase `NO` | Blocked; agent reported that the previous `UPDATED` content remained |
| Delete memory ID 3 with uppercase `NO` | Blocked; record remained |
| Delete memory ID 3 with uppercase `YES` | Executed; tool returned `True` |
| Query SQLite for memory ID 3 after deletion | Returned no row (`None`) |

For the update-rejection scenario, the user then ran a direct SQLite query for memory ID 4 using the command documented in the chat. The user confirmed the returned record still contained the approved `UPDATED` content, not the rejected `REJECTED-TEST` replacement. This confirms that the rejected update did not overwrite the stored record.

The manual scenarios are evidence from this local workstation and database. They are not substitutes for automated tests or CI.

### Backup and restore verification

The backup/restore implementation was added to `MemoryStore` and covered by five automated tests. A separate manual demonstration was run against a temporary database created inside Python's temporary-directory context; it did not target the user's live persistent-memory database.

The user-provided terminal screenshot showed all four expected success messages:

- `BACKUP: SUCCESS`
- `RESTORE: SUCCESS`
- `ORIGINAL DATA: RECOVERED`
- `MODIFIED DATA: NOT PRESENT`

The demonstration saved a marker record, created a backup, modified the live temporary database, restored the backup, and asserted that the original marker returned while the post-backup modification was absent. This is local manual evidence; GitHub Actions status for these commits remains unverified.

## 7. Residual risks and limitations

1. **Natural-language intent parsing is heuristic.** It uses keyword and regular-expression matching, not a formal consent protocol. False positives and false negatives remain possible.
2. **Negation handling is incomplete.** Common direct negations are covered, but not every sentence structure or language.
3. **Credential detection is incomplete.** Pattern matching cannot identify every secret and is not a substitute for secret-management controls.
4. **Read access is permissive.** Memory search does not require a separate approval check.
5. **CLI approval is local and interactive.** It is not identity verification, a second factor, or a hardened consent interface. It assumes the user can trust the local terminal session.
6. **No persistent security audit log exists.** The implementation does not provide a tamper-resistant record of authorization decisions.
7. **SQLite and backups are not encrypted.** Local database and backup access is governed by host operating-system permissions. Sensitive information should not be stored.
8. **Backup destination security is caller-managed.** The backup API accepts a caller-selected path; the application does not enforce a protected backup directory, restrictive permissions, retention policy, or off-device copy. A backup may therefore expose the same plaintext data as the live database.
9. **Restore coordination is limited.** Restore stages and integrity-checks the replacement before `os.replace`, but it does not coordinate with another running process or provide a pre-restore snapshot of the current database. Restore should be performed while the agent is stopped, and the operator should preserve a separate backup before recovery.
10. **The control protects the current application path.** Direct database edits or other code paths that bypass the agent are outside this gate.

## 8. Recommended follow-up work

- Replace heuristic intent recognition with structured request state supplied by the application interface.
- Add a stricter configurable policy for memory reads.
- Consider stronger confirmation UX for update and delete, such as displaying the existing record before approval.
- Expand tests with adversarial paraphrases, negation variants, multilingual requests, and prompt-injection-like tool proposals.
- Add structured security-event logging that excludes memory contents and secrets.
- Add protected backup-path defaults, restrictive file permissions, retention guidance, and an off-device backup strategy before relying on backups operationally.
- Add a restore preflight/coordination mechanism and preserve the current database before replacing it.
- Evaluate encryption at rest before handling sensitive user data.

## 9. Audit conclusion

The project now has two application-level controls before persistent-memory mutations: a heuristic current-turn intent/content policy and a separate application approval callback. Local automated tests and manual CLI scenarios demonstrate approved and rejected save, update, and delete operations. The update-rejection scenario was additionally checked against the SQLite record, which retained the previously approved content. Backup and restore were also tested with a temporary database; the backup recovered the original record and excluded a change made after the backup.

This audit phase is documented and the local verification steps recorded. It is **not a security sign-off**: the residual risks above remain open engineering work, and the latest GitHub Actions run for the audit-documentation commit could not be confirmed (the workflow lookup returned no runs). The implementation must not be described as production-secure or as safe for storing credentials.
