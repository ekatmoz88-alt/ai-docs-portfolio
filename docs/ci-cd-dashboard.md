---
sidebar_position: 0
title: "CI/CD & AI QA Dashboard"
slug: /ci-cd-dashboard
---

import QualityMetrics from '@site/src/components/QualityMetrics';

# CI/CD & AI QA Dashboard

A compact overview of the documentation quality pipeline in this repository. The workflow badge reports GitHub Actions status; the metric cards summarize checks configured in the current repository.

## Workflow status

[![Docs & AI QA Quality Gate](https://img.shields.io/github/actions/workflow/status/ekatmoz88-alt/ai-docs-portfolio/deploy-docs.yml?branch=main&label=Docs%20%26%20AI%20QA%20Quality%20Gate)](https://github.com/ekatmoz88-alt/ai-docs-portfolio/actions/workflows/deploy-docs.yml)

[Open workflow runs](https://github.com/ekatmoz88-alt/ai-docs-portfolio/actions/workflows/deploy-docs.yml)

## Quality metrics

<QualityMetrics />

## Pipeline flow

```mermaid
flowchart TD
    A["Push / Pull request / Manual run"] --> B["Checkout and install dependencies"]
    B --> C["Layer 1: Spectral contract lint"]
    C --> D["Layer 2: pytest AI QA and docs integrity"]
    D --> E["Layer 3: Docusaurus build and link gate"]
    E --> F{"Push to main?"}
    F -->|Yes| G["Layer 4: Upload and deploy Pages artifact"]
    F -->|No| H["Checks and build only"]
```

## Verification layers

<details>
<summary>OpenAPI contracts — Spectral</summary>

- Checks all three OpenAPI specifications against the configured Spectral rules.
- Enforces four error-level rules: operation description, operation ID, operation tags, and valid schema examples.
- Does not call the API server or validate runtime behavior.
- Specifications: [DocFlow API](https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/specs/docflow-api.yaml), [Orders API](https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/specs/orders-api.yaml), and [Consent Registry & Audit API](https://github.com/ekatmoz88-alt/ai-docs-portfolio/blob/main/specs/consent-registry-api.yaml).

</details>

<details>
<summary>AI QA — Python regression tests</summary>

- Checks source support for extracted taxpayer IDs, declaration years, and amounts.
- Enforces `humanReviewRequired = true` and the `confidenceScore >= 0.90` threshold.
- Uses synthetic fixtures; does not call an LLM.
- Does not perform full JSON Schema validation of live API responses.

</details>

<details>
<summary>Documentation Build & Link Gate — Docusaurus</summary>

- Builds the static documentation site.
- Uses `onBrokenLinks: "throw"` to fail the build on broken links.
- Pytest checks Mermaid structure, internal Markdown links and RU/EN codelab parity.
- Does not test backend functionality.

</details>

<details>
<summary>Deployment — GitHub Pages</summary>

- Uploads and deploys the generated static-site artifact.
- Deployment runs only after the quality gate succeeds and only for a push to main; pull requests and manual workflow runs do not deploy.
- A successful deployment proves publication of the static site, not availability of an API or AI service.

</details>

## Project documentation

- [DocFlow AI Sandbox API Reference](/api-doc-plugin/docflow-ai-sandbox-api)
- [Orders API Reference](/api/orders/orders-api)
- [Consent Registry & Audit API Reference](/api/consent-registry/consent-registry-audit-api)
- [Russian Codelab: Docs-as-Code & AI QA CI/CD](/codelabs/setup-docs-ci)
- [English Codelab: Docs-as-Code & AI QA CI/CD](/codelabs/setup-docs-ci-en)
- [AI QA claim validation methodology](/ai-qa-verification/claim-pipeline)
- [API & architecture overview](/api-architecture/overview)
- [Architecture Decision Records](/adr/monorepo-docs-as-code)
- [Glossary](/glossary)
- [Changelog](/changelog)

## Public site and source

- [Open the published documentation site](https://ekatmoz88-alt.github.io/ai-docs-portfolio/)
- [Open the GitHub repository](https://github.com/ekatmoz88-alt/ai-docs-portfolio)

> **Evidence boundary:** this page reports checks defined in repository files. A green workflow badge is evidence of a successful workflow run; it is not evidence that a production LLM or API is running.
