---
title: ADR 0001 — Monorepo Docs-as-Code
---

# ADR 0001: Monorepo Docs-as-Code

- **Status:** Accepted
- **Decision date:** 2026-12-29

## Context

API contracts, documentation, tests and the portal UI must evolve together. Keeping them in separate repositories makes it harder to review whether published documentation matches its OpenAPI contract and automated checks.

## Decision

Use one **monorepo**. The repository keeps these related assets side by side:

- docs/ — user-facing documentation, API references and engineering decisions;
- specs/ — versioned OpenAPI contracts;
- tests/ — deterministic contract, AI QA, Mermaid and documentation-integrity checks;
- src/ — Docusaurus UI components and styles;
- .github/workflows/ — automated quality gates and controlled publication.

The pipeline has four control layers:

1. **Contract:** Spectral validates OpenAPI specifications.
2. **AI QA:** pytest checks deterministic validators and regression cases.
3. **Documentation build:** Docusaurus compiles the portal and enforces onBrokenLinks: throw; pytest also checks internal links, Mermaid structure and RU/EN codelab parity.
4. **Deployment:** GitHub Pages publication is permitted only after green CI and only for a push to main.

## Evidence boundary

A green CI run confirms that configured contract lint, regression tests and the static documentation build passed. It does **not** prove that a production LLM or API is running correctly. A successful Pages deployment confirms publication of the generated static site, not production runtime behavior.

## Consequences

Changes to contracts, documentation and tests can be reviewed in one pull request. CI provides repeatable evidence while keeping production runtime claims outside the scope of repository checks.
