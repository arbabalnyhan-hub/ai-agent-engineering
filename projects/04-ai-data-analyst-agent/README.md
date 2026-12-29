# Project 04 — AI Data Analyst Agent

**Status:** Planned

## Objective

Build a Python agent that inspects a bounded dataset, proposes analyses, executes approved analytical operations, and reports results with reproducible evidence.

## Learning outcomes

- Inspect tabular data and infer schema safely.
- Validate analytical requests.
- Separate generated analysis plans from execution.
- Produce reproducible tables and visualizations.
- Check numerical outputs and communicate uncertainty.

## Planned architecture

Dataset → profiling → analysis request → plan → validation → controlled Python analysis → result checks → report.

## Planned chapters

1. Problem definition and dataset contract
2. Architecture and execution boundaries
3. Python environment and sample data
4. Data profiling and validation
5. Analysis planning
6. Controlled computation and visualization
7. Interpretation and report generation
8. Tests and numerical verification
9. Data security and analytical limitations
10. Reproducible end-to-end build

Untrusted code execution will not be enabled by default.
