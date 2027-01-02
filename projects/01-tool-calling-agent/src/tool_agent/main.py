"""Command-line entry point for the Claude-powered tool-calling agent."""
from .agent import Agent
from .claude_client import ClaudeClient
from .memory import MemoryStore
from .tools import build_registry


def display_tool_result(name: str, payload: dict) -> None:
    """Print a concise, observable record of local tool execution."""
    if payload.get("ok"):
        print(f"\n[TOOL EXECUTED] {name} -> {payload.get('result')}")
    else:
        print(f"\n[TOOL FAILED] {name} -> {payload.get('error')}")


def approve_memory_operation(name: str, arguments: dict) -> bool:
    """Ask the local CLI user to approve one exact persistent-memory mutation."""
    labels = {
        "remember_information": "SAVE a new memory",
        "update_memory": "UPDATE an existing memory",
        "forget_memory": "DELETE an existing memory",
    }
    label = labels.get(name)
    if label is None:
        return False

    print("\\n[MEMORY APPROVAL REQUIRED]")
    print(f"Operation: {label}")
    if name == "remember_information":
        print(f"Content to save: {arguments.get('content', '')}")
        print(f"Tags: {arguments.get('tags', '')}")
    elif name == "update_memory":
        print(f"Memory ID: {arguments.get('memory_id')}")
        print(f"Replacement content: {arguments.get('content', '')}")
    else:
        print(f"Memory ID to delete: {arguments.get('memory_id')}")

    try:
        answer = input("Approve this exact operation? Type YES to approve: ").strip()
    except (KeyboardInterrupt, EOFError):
        print("\\nApproval cancelled.")
        return False
    return answer == "YES"


def main() -> None:
    model = ClaudeClient()
    memory_store = MemoryStore()
    agent = Agent(
        model,
        build_registry(memory_store),
        on_tool_result=display_tool_result,
        approve_memory_operation=approve_memory_operation,
    )
    print(f"Tool-calling agent ready (model: {model.model}). Type 'exit' to quit.")
    print(f"Local memory database: {memory_store.database_path}")
    while True:
        try:
            prompt = input("\nYou: ").strip()
            if prompt.lower() in {"exit", "quit"}:
                break
            if prompt:
                print("\nAgent:", agent.run(prompt))
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye.")
            break
        except Exception as exc:
            print(f"\nError: {exc}")


if __name__ == "__main__":
    main()
