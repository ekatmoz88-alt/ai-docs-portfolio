---
title: ADR 0002 — Zero-Storage Consent Architecture
---

# ADR 0002: Zero-Storage Consent Architecture

- **Status:** Accepted
- **Decision date:** 2026-12-29

## Context

Consent capture must be protected by quota admission while retaining auditable proof without storing original personal-data values.

## Decision

Use a two-step protocol:

1. POST `/api/v2/projects/{projectId}/pageviews` checks quota and issues a short-lived, one-time grant_id.
2. POST `/api/v2/projects/{projectId}/consents` records consent only when the supplied grant_id is valid and unused.

Keep the two hashes separate:

- **UF_HASH** identifies the consent record and is used to retrieve it for audit.
- **user_hash** is an HMAC-derived integrity value calculated from temporary personal-data input. It is not a record identifier. Original personal-data values are not persisted.

Mask IPv4 addresses to the /16 network boundary (for example, 192.168.34.91 becomes 192.168.0.0).

When the active consent text or policy changes, advance UF_CONSENT_REVISION. Resetting the active revision must not delete historical consent records: old evidence remains available for audit under its original revision.

## Consequences

Quota admission and consent persistence have separate responsibilities. Audit lookup uses UF_HASH; integrity checks use user_hash. Revision changes are explicit and preserve historical evidence.
