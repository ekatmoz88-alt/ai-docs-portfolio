---
title: Glossary
---

# Glossary

| Term | Meaning |
|---|---|
| UF_HASH | Unique identifier of a stored consent record. Used to retrieve the record for audit; it is not the personal-data integrity hash. |
| user_hash | HMAC-derived integrity value calculated from temporary personal-data input. Original values are not persisted; this hash is not a consent-record ID. |
| grant_id | Short-lived, one-time admission token issued after a pageview passes quota checks. Required before a consent can be recorded. |
| event_id | Identifier supplied with a pageview event so the quota service can recognize the event and handle duplicate delivery consistently. |
| UF_CONSENT_REVISION | Revision marker for the active consent text or policy. Advancing or resetting the active revision does not erase historical consent records. |
| Evidence Boundary | The limit of what repository checks prove. Green CI confirms configured tests, contract lint and static-site build, not production API or LLM runtime behavior. |
| Human-in-the-Loop | A required human review and confirmation step before an AI-generated document draft can proceed to a consequential action such as signing or submission. |
| RFC 9457 ProblemDetails | Standard JSON problem-details format for communicating HTTP API errors, commonly served as application/problem+json. |
