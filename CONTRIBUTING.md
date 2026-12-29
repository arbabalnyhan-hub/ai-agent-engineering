# Contribution and chapter quality standard

This repository is a practical engineering catalogue. Contributions should be reproducible, reviewable, and evidence-based.

## Before submitting

- State the project and chapter objective.
- Record supported Python versions and tested operating systems.
- Pin or constrain dependencies appropriately.
- Keep credentials out of source control; provide safe `.env.example` placeholders.
- Include tests for core behavior and important failure paths.
- Document setup, execution, expected output, and limitations.
- Verify that code in the chapter matches the repository implementation.

## Evidence labels

Use these labels accurately:

- **Planned:** design intent only; no implementation claimed.
- **In progress:** partial implementation exists.
- **Implemented:** code exists, but may not have passed full verification.
- **Verified:** the documented verification steps were run and results recorded.

Never label a feature verified based only on a diagram, description, or unexecuted code.

## Technical chapter structure

1. Problem and intended behavior
2. Prerequisites
3. Architecture and data/control flow
4. Project tree
5. Complete code and configuration
6. Install and run
7. Expected output
8. Tests and failure cases
9. Security, limitations, and trade-offs
10. References

Keep examples minimal enough to follow, but complete enough to run.
