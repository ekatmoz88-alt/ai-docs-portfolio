---
slug: /en
sidebar_position: 1
title: Portfolio overview
---

<div className="language-switch" style={{display: 'flex', gap: '0.5rem', marginBottom: '1.5rem'}}>
  <a className="button button--secondary button--sm" href="/ai-docs-portfolio/" aria-label="Русская версия">RU</a>
  <a className="button button--primary button--sm" href="/ai-docs-portfolio/en/" aria-label="English version">ENG</a>
</div>

# Systems Analysis, API Architecture & AI Verification

Welcome to this engineering portfolio. It brings together end-to-end case studies in **integration design**, **Docs-as-Code**, and **generative AI quality assurance (LLM Verification)**.

> **Security and confidentiality:** All architecture diagrams, API contracts, and test datasets are anonymized. Interactions with external government and corporate environments are represented through isolated test gateways (Sandbox / Mock Gateways).

---

## Key sections

| Section | What it covers | Practical artifact |
| :--- | :--- | :--- |
| **[API & Architecture](/ai-docs-portfolio/api-architecture/overview)** | Design of an eight-module document workflow portal, trust boundaries, C4 and sequence diagrams | OpenAPI 3.1 specification at `specs/docflow-api.yaml`, linted with Spectral |
| **[AI Verification (AI QA)](/ai-docs-portfolio/ai-qa-verification/claim-pipeline)** | Method for checking LLM responses, detecting hallucinations in document fields, and applying Human-in-the-Loop controls | Python regression tests (`pytest`) for checking extracted values against source text |
| **[Codelabs](/ai-docs-portfolio/codelabs/setup-docs-ci-en)** | Step-by-step engineering guides for documentation automation and contract checks | Linter configuration (`.spectral.yaml`) and build pipeline definitions |

---

## Technology stack and standards

### 1. Systems analysis and API design
- **Contracts and data schemas:** REST API, OpenAPI 3.1, SOAP/WSDL, XML/XSD, JSON Schema, SQL (PostgreSQL, SQLite).
- **Modeling and notation:** C4 Model, UML Sequence, BPMN 2.0, ER diagrams, Mermaid, PlantUML.
- **Security and protocols:** OAuth 2.0 (Authorization Code, Scopes), trust boundaries, operation auditing, and isolated electronic-signature workflows.

### 2. AI verification and context engineering (AI QA)
- **Faithfulness checks:** Verification of extracted facts (OCR / LLM Extraction) without changing numeric or identifying fields such as taxpayer IDs, amounts, dates, and codes.
- **Methods and frameworks:** Deterministic checks, source-grounding tests, and tools such as `pytest`.
- **Architectural safeguards:** Mandatory human review (`humanReviewRequired`) before electronic signing and submission.

### 3. Docs-as-Code and automation (CI/CD)
- **Documentation platforms:** Docusaurus, VitePress, MkDocs Material, Redoc, Markdown / MDX.
- **Pipeline quality checks:** API specification linting with Spectral, broken-link checks during builds, and publication through GitHub Actions to GitHub Pages and Vercel.

---

## End-to-end case study

1. **API contract design:** `specs/docflow-api.yaml` describes a document lifecycle, from a draft-generation request (`POST /documents/generate`) to electronic signing and submission to a test gateway.
2. **Automated linting:** The contract is checked against rules in `.spectral.yaml`, including required descriptions, operation identifiers, and valid examples.
3. **Logic visualization:** The [API architecture page](/ai-docs-portfolio/api-architecture/overview) contains a C4 context diagram and a sequence diagram showing interactions between the user, AI generator, cryptographic service, and audit log.

---

<div style={{marginTop: '1.5rem'}}>
  <a className="button button--primary" href="/ai-docs-portfolio/ci-cd-dashboard/">Open the CI/CD & AI QA Dashboard</a>
</div>
