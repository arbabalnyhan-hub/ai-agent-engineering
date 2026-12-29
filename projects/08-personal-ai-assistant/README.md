# Project 08 — Personal AI Assistant

**Status:** Planned

## Objective

Build a modular assistant that supports conversation, selected tools, and user-controlled memory boundaries.

## Learning outcomes

- Separate conversation state from durable memory.
- Define memory write and retrieval policies.
- Expose a bounded tool interface.
- Support user inspection and control.
- Evaluate continuity without retaining unnecessary data.

## Planned architecture

User input → dialogue manager → intent/task handling → optional memory retrieval → tool policy → response; explicit memory policy governs durable writes.

## Planned chapters

1. Requirements and privacy model
2. Assistant architecture and state
3. Environment and model interface
4. Conversation loop
5. Tool integration
6. Memory design and retrieval
7. User controls and data lifecycle
8. Tests and continuity evaluation
9. Security and privacy limitations
10. Reproducible end-to-end build

Memory behavior will be documented precisely; no implicit or unlimited retention is intended.
