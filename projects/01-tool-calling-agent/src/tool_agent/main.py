"""Command-line entry point."""
import os
from .agent import Agent
from .ollama_client import OllamaClient
from .tools import build_registry

def main() -> None:
    host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
    model = os.getenv("OLLAMA_MODEL", "qwen3:4b")
    agent = Agent(OllamaClient(host=host, model=model), build_registry())
    print(f"Tool-calling agent ready (model: {model}). Type 'exit' to quit.")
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
