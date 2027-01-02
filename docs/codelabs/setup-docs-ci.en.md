---
sidebar_position: 2
title: "Codelab: Docs-as-Code & AI QA CI/CD"
sidebar_label: "Codelab: Docs-as-Code & AI QA (EN)"
slug: /codelabs/setup-docs-ci-en
---

# Codelab: Building an Evidence-Based CI/CD Pipeline for Documentation and AI QA

This codelab demonstrates how to combine OpenAPI 3.1 specification linting, automated regression tests for AI-generated draft validation, and Docusaurus deployment in a GitHub Actions pipeline.

The project uses synthetic test fixtures to verify validation rules. It does not test a live LLM service or a production API.

## Step 1. Configuring API Linting Rules with Spectral

The repository stores its Spectral configuration in `.spectral.yaml`:

```yaml
extends: ["spectral:oas"]
rules:
  operation-description: error
  operation-operationId: error
  operation-tags: error
  oas3-valid-schema-example: error
  info-contact: off
```

The rules require API operations to include descriptions, operation IDs, and tags. They also enable validation of schema examples.

The project declares `@stoplight/spectral-cli` in `package.json` (version range `^6.17.1`). The lock file records the resolved dependency tree.

Run the linter:

```bash
npx spectral lint specs/*.yaml --fail-severity=error
```

This command checks OpenAPI specification files against the configured rules. It does not verify the behavior of a running API.

## Step 2. Implementing the AI QA Validation Gate

The Python validator is located in:

`tests/test_ai_claims.py`

The function `verify_ai_draft` checks a supplied payload against source text and a set of deterministic validation rules.

The current implementation verifies:

- `humanReviewRequired` must be strictly `true`;
- `confidenceScore` must be a numeric value of at least `0.90`; boolean values are rejected;
- `extractedFields` must be a non-empty object;
- `taxpayerId` must contain exactly 10 or 12 digits and must be present in the source text;
- when `declarationYear` is supplied, it must contain four digits and be present in the source text;
- when `amountRub` is supplied, it must be a valid, non-negative decimal value and match a supported numeric representation in the source text.

The amount check uses `Decimal` conversion and digit-boundary-aware matching. This prevents a value such as `15400` from being accepted merely because it appears as part of `154000`. It is still a text-matching check, not semantic document understanding.

The validator reports explicit error categories:

- `P0_HALLUCINATION` — an extracted value cannot be found in the source;
- `P0_POLICY` — the human review requirement is violated;
- `P1_LOW_CONFIDENCE` — the confidence score is below the configured threshold or has an invalid type;
- `P0_EMPTY_FIELDS` — no extracted fields are available;
- `P0_FORMAT` — an extracted value has an invalid format or type.

Run the regression tests:

```bash
pytest -v tests/test_ai_claims.py
```

The test file currently contains seven deterministic tests using synthetic source text and predefined payloads. They exercise the validator; they do not invoke a live AI model.

### Relationship to the OpenAPI contract

The API contract defines the corresponding response fields in `DocumentDraftResponse`:

- `humanReviewRequired` — boolean constrained to `true`;
- `confidenceScore` — numeric confidence value;
- `extractedFields` — extracted document attributes.

The operation is `generateDocumentDraft`, exposed through `POST /documents/generate` in `specs/docflow-api.yaml`.

Spectral validates the OpenAPI specification itself. The Python tests do not call this endpoint and do not perform full JSON Schema validation of actual API responses.

## Step 3. Building and Deploying Documentation with GitHub Actions

The workflow is defined in:

`.github/workflows/deploy-docs.yml`

It contains two jobs:

1. `quality-gate-and-build` — runs automated checks and builds the documentation site.
2. `deploy` — publishes the generated GitHub Pages artifact after the quality gate succeeds.

The quality-gate job:

1. Checks out the repository.
2. Sets up Python 3.11 and runs `pytest -v tests/`.
3. Sets up Node.js 20 and installs dependencies using `npm ci`.
4. Runs Spectral against the OpenAPI specifications.
5. Copies `specs/docflow-api.yaml` into the static assets directory.
6. Builds the Docusaurus site using `npm run build`.
7. Uploads the generated `build/` directory as a GitHub Pages artifact.

The deployment job waits for the quality-gate job to succeed, receives the uploaded artifact, and publishes it using actions/deploy-pages@v5. Both artifact upload and deployment are gated to pushes to main.

The deployment job receives the required permissions:

- `pages: write` — allows publishing the GitHub Pages artifact;
- `id-token: write` — allows the deployment action to request an OIDC token.

These permissions are scoped to the deployment job rather than granted to the entire workflow.

The workflow deploys the site only for a push to the main branch. Pull requests and manual workflow runs execute validation and build checks but do not publish the site.

## Step 4. Understanding the Verification Boundaries

| Layer | What it verifies | What it does not verify |
|---|---|---|
| Spectral | OpenAPI specification structure and configured rules | Runtime API behavior |
| Pytest | Python validator behavior using synthetic fixtures | Accuracy of a live LLM |
| Docusaurus build | Static documentation site compilation and broken-link checks | Backend functionality |
| GitHub Pages deployment | Publication of the generated static site | Availability of an API or AI service |

The Python validator performs deterministic source-text checks. These checks help detect unsupported extracted values, but text matching is not equivalent to semantic verification.

The current Python tests do not perform full JSON Schema validation of actual API responses.

## Expected Result

After a successful workflow run:

- OpenAPI specifications pass the configured Spectral rules;
- Python regression tests pass;
- Docusaurus generates the static documentation site;
- GitHub Actions uploads the build artifact;
- the deployment job publishes the artifact to GitHub Pages.

A successful pipeline confirms that the configured checks and static-site deployment completed. It does not prove that a production API or LLM service is operational.

## Summary

This project demonstrates an evidence-based Docs-as-Code workflow that combines:

- OpenAPI specification linting;
- automated Python regression tests;
- source-grounded validation of extracted fields;
- documentation build verification;
- controlled GitHub Pages deployment.

The key principle is to distinguish between what the pipeline actually verifies and what remains outside its scope.
