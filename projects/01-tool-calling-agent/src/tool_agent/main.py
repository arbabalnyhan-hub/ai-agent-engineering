"""Command-line entry point for the Claude-powered tool-calling agent."""
from .agent import Agent
from .claude_client import ClaudeClient
from .tools import build_registry


def main() -> None:
    model = ClaudeClient()
    agent = Agent(model, build_registry())
    print(f"Tool-calling agent ready (model: {model.model}). Type 'exit' to quit.")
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
