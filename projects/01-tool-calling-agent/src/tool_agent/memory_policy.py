"""Deterministic policy checks for persistent-memory tool execution.

These checks are a local safety gate, not a substitute for OS-level security,
encryption, or human approval for high-impact operations.
"""
import re


_WRITE_INTENTS = {
    "remember_information": (
        re.compile(r"\bremember\b", re.IGNORECASE),
        re.compile(r"\bsave\b", re.IGNORECASE),
        re.compile(r"\bstore\b", re.IGNORECASE),
        re.compile(r"\bkeep\b.{0,40}\bin memory\b", re.IGNORECASE),
        re.compile(r"\bnote\s+(?:that|this)\b", re.IGNORECASE),
    ),
    "update_memory": (
        re.compile(r"\bupdate\b.{0,40}\bmemory\b", re.IGNORECASE),
        re.compile(r"\bchange\b.{0,40}\bmemory\b", re.IGNORECASE),
        re.compile(r"\bcorrect\b.{0,40}\bmemory\b", re.IGNORECASE),
        re.compile(r"\bedit\b.{0,40}\bmemory\b", re.IGNORECASE),
        re.compile(r"\breplace\b.{0,40}\bmemory\b", re.IGNORECASE),
    ),
    "forget_memory": (
        re.compile(r"\bforget\b.{0,40}\bmemory\b", re.IGNORECASE),
        re.compile(r"\bdelete\b.{0,40}\bmemory\b", re.IGNORECASE),
        re.compile(r"\bremove\b.{0,40}\bmemory\b", re.IGNORECASE),
        re.compile(r"\berase\b.{0,40}\bmemory\b", re.IGNORECASE),
    ),
}

_SENSITIVE_PATTERNS = (
    re.compile(r"\b(?:password|passphrase|secret|api[_ -]?key|access[_ -]?token|refresh[_ -]?token|private[_ -]?key|client[_ -]?secret)\b", re.IGNORECASE),
    re.compile(r"\bsk-[A-Za-z0-9_-]{12,}\b"),
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


def authorize_memory_tool(tool_name: str, user_message: str, arguments: dict) -> tuple[bool, str]:
    """Return whether the current user turn explicitly authorizes this operation."""
    if tool_name == "search_memories":
        return True, "Memory search is a read-only operation."

    patterns = _WRITE_INTENTS.get(tool_name)
    if patterns is None:
        return True, "Tool is not a persistent-memory write operation."

    negated_intent = re.search(
        r"\\b(?:do not|don't|never|not)\\s+(?:please\\s+)?"
        r"(?:remember|save|store|update|change|correct|edit|replace|forget|delete|remove|erase)\\b",
        user_message,
        re.IGNORECASE,
    )
    if negated_intent or not any(pattern.search(user_message) for pattern in patterns):
        return False, (
            f"Blocked {tool_name}: the current user message does not contain "
            "an explicit request for this memory operation."
        )

    if tool_name in {"update_memory", "forget_memory"}:
        memory_id = arguments.get("memory_id")
        explicit_id = re.search(
            r"\\bmemory\\s*(?:id\\s*)?#?\\s*(\\d+)\\b",
            user_message,
            re.IGNORECASE,
        )
        if not explicit_id or not isinstance(memory_id, int) or int(explicit_id.group(1)) != memory_id:
            return False, (
                f"Blocked {tool_name}: the user must explicitly identify the "
                "same memory ID being changed or deleted."
            )

    content = arguments.get("content", "")
    if tool_name in {"remember_information", "update_memory"}:
        if not isinstance(content, str):
            return False, "Blocked memory write: content must be text."
        if any(pattern.search(content) for pattern in _SENSITIVE_PATTERNS):
            return False, (
                "Blocked memory write: the content appears to contain a credential "
                "or secret. Do not store passwords, tokens, or private keys."
            )

    return True, "Explicit user intent detected for this memory operation."
