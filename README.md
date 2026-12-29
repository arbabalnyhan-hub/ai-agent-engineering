# AI Agent Engineering

A practical, Python-first engineering catalogue for designing, implementing, testing, and documenting intelligent AI agents.

The catalogue is planned as **10 independent projects**, each developed as a reproducible engineering tutorial series. The target publication plan is **10 technical chapters per project (100 chapters total)**, supported by source code, tests, architecture diagrams, and companion PDF manuals.

> **Project status:** Initial repository scaffold. The projects and implementations are not yet complete. Each implementation will be marked as planned, in progress, implemented, or verified based on actual work and test evidence.

## Catalogue

| # | Project | Focus |
|---|---|---|
| 01 | [Tool-Calling AI Agent](projects/01-tool-calling-agent/) | A Python agent that selects and invokes explicitly registered tools. |
| 02 | [Autonomous Research Agent](projects/02-autonomous-research-agent/) | Structured research, source collection, and evidence-grounded synthesis. |
| 03 | [Knowledge-Based AI Agent](projects/03-knowledge-based-agent/) | Retrieval and reasoning over a defined knowledge base. |
| 04 | [AI Data Analyst Agent](projects/04-ai-data-analyst-agent/) | Data inspection, analysis, and reproducible reporting. |
| 05 | [AI Coding Agent](projects/05-ai-coding-agent/) | Controlled code generation, inspection, and test execution. |
| 06 | [Computer-Use AI Agent](projects/06-computer-use-agent/) | Safe interaction with a controlled computer environment. |
| 07 | [AI Business Operations Agent](projects/07-business-operations-agent/) | Workflow-oriented business task support with permissions and auditability. |
| 08 | [Personal AI Assistant](projects/08-personal-ai-assistant/) | A modular assistant with tools, memory boundaries, and user controls. |
| 09 | [Multi-Agent System](projects/09-multi-agent-system/) | Coordinated specialist agents with explicit communication contracts. |
| 10 | [Production-Ready AI Agent System](projects/10-production-ready-agent-system/) | Reliability, observability, security, evaluation, and deployment practices. |

## Repository principles

- **Independent projects:** Each project has its own requirements, architecture, implementation, tests, and documentation.
- **Python first:** Python is the primary implementation language unless a documented technical reason requires otherwise.
- **Reproducibility:** Instructions must allow another developer to recreate the environment and run the example.
- **Evidence over claims:** A feature is called implemented or verified only when supported by code and relevant test or execution evidence.
- **Security by design:** Secrets are never committed. Tool permissions, input validation, and execution boundaries are documented.
- **Frameworks with reasons:** Frameworks are introduced only when their value and trade-offs are explained.

## Standard chapter format

Each technical chapter should include the relevant parts of:

1. Objective and use case
2. Prerequisites and environment
3. Architecture and design decisions
4. Project structure
5. Complete implementation
6. Configuration and execution instructions
7. Expected output
8. Tests and failure cases
9. Security considerations and limitations
10. References

Chapters will be self-contained where practical and link to the corresponding source code and tests.

## Getting started

The repository scaffold is being prepared. No project implementation is currently represented as complete.

When a project is ready, its directory will contain its own README, dependency specification, source code, tests, and chapter documentation.

## License

No license has been selected yet. Until one is added, do not assume that the repository grants reuse or redistribution rights.
