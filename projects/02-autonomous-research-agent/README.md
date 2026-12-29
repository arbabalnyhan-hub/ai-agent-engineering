# Project 02 — Autonomous Research Agent

**Status:** Planned

## Objective

Build a research workflow that decomposes a question, gathers information from permitted sources, tracks evidence, and produces a synthesis that distinguishes sourced facts from uncertainty.

## Learning outcomes

- Decompose a research question into sub-questions.
- Retrieve information through explicitly configured sources.
- Preserve source metadata and trace claims to evidence.
- Detect conflicting or insufficient evidence.
- Produce a structured report with limitations.

## Planned architecture

Research question → planner → query generation → source adapters → evidence store → synthesis → citation and coverage checks → report.

## Planned chapters

1. Research requirements and evaluation criteria
2. Architecture and evidence model
3. Environment and source-adapter contracts
4. Query planning and decomposition
5. Retrieval and source normalization
6. Evidence storage and provenance
7. Synthesis and citation checks
8. Tests, coverage, and failure cases
9. Safety, source quality, and limitations
10. Reproducible end-to-end build

No live source integration is claimed at this stage.
