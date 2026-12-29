# Project 07 — AI Business Operations Agent

**Status:** Planned

## Objective

Build an agent that supports a narrow business workflow using explicit task definitions, permission checks, approval gates, and an auditable record of actions.

## Learning outcomes

- Convert a business process into explicit states and transitions.
- Integrate bounded service adapters.
- Separate read operations from state-changing operations.
- Require approval for consequential actions.
- Verify outcomes and record audit events.

## Planned architecture

Business request → workflow planner → policy and permission checks → service adapter → approval gate (when required) → execution → verification → audit record.

## Planned chapters

1. Workflow selection and requirements
2. Architecture and state model
3. Environment and adapter contracts
4. Workflow planning
5. Read-only integrations
6. Approval-gated write operations
7. Verification and audit trail
8. Tests and operational evaluation
9. Security, privacy, and failure handling
10. Reproducible end-to-end build

The first workflow will be selected before implementation; no external business integration is claimed yet.
