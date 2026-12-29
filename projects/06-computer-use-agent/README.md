# Project 06 — Computer-Use AI Agent

**Status:** Planned

## Objective

Build a computer-use agent for a controlled test environment, with explicit action boundaries, observation, verification, and a human approval path for sensitive actions.

## Learning outcomes

- Model the observe–decide–act–verify loop.
- Represent UI observations and action intents.
- Restrict actions to an allow-list.
- Detect failed or ambiguous actions.
- Stop and request approval when required.

## Planned architecture

Task → observation → state interpretation → action proposal → policy gate → approved UI action → post-action observation → verification.

## Planned chapters

1. Scope, sandbox, and safety requirements
2. Observe–act–verify architecture
3. Test environment and instrumentation
4. Observation representation
5. Action planning and policy checks
6. Controlled UI interaction
7. Verification and recovery
8. Tests and scenario evaluation
9. Permissions, privacy, and limitations
10. Reproducible end-to-end build

Initial development will target a disposable, non-production environment.
