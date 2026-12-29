# Project 05 — AI Coding Agent

**Status:** Planned

## Objective

Build a coding assistant that can inspect a constrained workspace, propose code changes, run approved checks, and report exactly what changed.

## Learning outcomes

- Represent repository context.
- Generate patch-based changes.
- Review diffs before applying them.
- Run tests through a controlled command interface.
- Report failures and preserve an audit trail.

## Planned architecture

Task → repository inspection → change plan → patch proposal → validation/approval → patch application → tests → diff and result report.

## Planned chapters

1. Requirements and safe workspace model
2. Architecture and patch lifecycle
3. Environment and sample repository
4. Repository inspection
5. Change planning and patch generation
6. Diff review and controlled application
7. Test execution and feedback loop
8. Evaluation and regression tests
9. Security, permissions, and auditability
10. Reproducible end-to-end build

The agent will not be given unrestricted filesystem or shell access.
