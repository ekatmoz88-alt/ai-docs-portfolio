---
sidebar_position: 0
title: "CI/CD & AI QA Dashboard"
slug: /ci-cd-dashboard
---

# CI/CD & AI QA Dashboard

A compact overview of the documentation quality pipeline in this repository. The dashboard describes configured checks and links to their implementation. The workflow badge below reports GitHub Actions status; the other figures describe repository configuration, not live production telemetry.

## Workflow status

[![Docs & AI QA Quality Gate](https://img.shields.io/github/actions/workflow/status/ekatmoz88-alt/ai-docs-portfolio/deploy-docs.yml?branch=main&label=Docs%20%26%20AI%20QA%20Quality%20Gate)](https://github.com/ekatmoz88-alt/ai-docs-portfolio/actions/workflows/deploy-docs.yml)

[Open workflow runs](https://github.com/ekatmoz88-alt/ai-docs-portfolio/actions/workflows/deploy-docs.yml)

## Pipeline at a glance

| Component | Configured scope | Source |
|---|---|---|
| API contract linting | Spectral CLI `^6.17.1`; 4 error-level rules and one disabled rule | [`.spectral.yaml`](https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/.spectral.yaml) |
| AI QA validator | 7 deterministic tests using synthetic fixtures | [`tests/test_ai_claims.py`](https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/tests/test_ai_claims.py) |
| Documentation build | Docusaurus; strict broken-link handling | [`docusaurus.config.js`](https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/docusaurus.config.js) |
| CI/CD workflow | 2 jobs: quality gate/build and deployment | [`deploy-docs.yml`](https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/.github/workflows/deploy-docs.yml) |

## Pipeline flow

```mermaid
flowchart TD
    A["Push to main / Pull request / Manual run"] --> B["Checkout"]
    B --> C["Python 3.11 + pytest"]
    C --> D["Node.js 20 + npm ci"]
    D --> E["Spectral: OpenAPI lint"]
    E --> F["Docusaurus build"]
    F --> G["Upload Pages artifact"]
    G --> H{"Push or manual run on main?"}
    H -->|Yes| I["Deploy to GitHub Pages"]
    H -->|No: pull request| J["Checks and build only"]
```

## Verification layers

<details>
<summary>OpenAPI contract — Spectral</summary>

- Checks the specification against the configured Spectral rules.
- Does not call the API server or validate runtime behavior.
- Specification: [`specs/docflow-api.yaml`](https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/specs/docflow-api.yaml).

</details>

<details>
<summary>AI QA — Python regression tests</summary>

- Checks source support for extracted taxpayer IDs, declaration years, and amounts.
- Enforces `humanReviewRequired = true` and the `confidenceScore >= 0.90` threshold.
- Uses synthetic fixtures; does not call an LLM.
- Does not perform full JSON Schema validation of live API responses.

</details>

<details>
<summary>Documentation — Docusaurus</summary>

- Builds the static documentation site.
- Uses `onBrokenLinks: "throw"` to fail the build on broken links.
- Does not test backend functionality.

</details>

<details>
<summary>Deployment — GitHub Pages</summary>

- Uploads and deploys the generated static-site artifact.
- Deployment runs only after the quality gate succeeds and only for pushes or manual runs on `main`.
- A successful deployment proves publication of the static site, not availability of an API or AI service.

</details>

## Project documentation

- [DocFlow AI Sandbox API Reference](/api-doc-plugin/docflow-ai-sandbox-api)
- [Orders API Reference](/api/orders/orders-api)
- [Russian Codelab: Docs-as-Code & AI QA CI/CD](/codelabs/setup-docs-ci)
- [English Codelab: Docs-as-Code & AI QA CI/CD](/codelabs/setup-docs-ci-en)
- [AI QA claim validation methodology](/ai-qa-verification/claim-pipeline)
- [API & architecture overview](/api-architecture/overview)

## Public site and source

- [Open the published documentation site](https://ekatmoz88-alt.github.io/ai-docs-portfolio/)
- [Open the GitHub repository](https://github.com/ekatmoz88-alt/ai-docs-portfolio)

> **Evidence boundary:** this page reports the checks defined in repository files. A green workflow badge is evidence of a successful workflow run; it is not evidence that a production LLM or API is running.
