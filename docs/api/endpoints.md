# A request through the service

Use one origin and prefix the paths below with /api/v1. The JSON contract and the machine-readable OpenAPI snapshot ship in docs/api. All session-protected writes carry the current X-CSRF-Token header. A JSON body may contain at most 65,536 bytes. The local service accepts a fixed content length. Validation errors omit submitted values.

| Method and path | Allowed role and inputs | Effect on success |
|---|---|---|
| GET /config | Public | Read whether the picker is enabled. |
| POST /login | Public, role and optional password | Set an HttpOnly, SameSite Strict cookie. Return current role and CSRF token. |
| GET /session | Active role | Restore role and token. |
| POST /logout | Active role, empty object | Revoke the session and expire its cookie. |
| GET /workspace | Active role | Return the authorised role projection and record access. |
| GET /notes/{id} | Clinician | Return conversation, draft, cues, decisions and revision. |
| GET /notes/{id}/history | Clinician | List versioned review decisions in reverse order. |
| PUT /notes/{id} | Clinician, version and decisions | Replace the saved review set, validate and increment. |
| POST /notes/{id}/sign | Clinician, version, attest and omissions_checked | Seal a complete review, return the signed time and version. |
| POST /requests | Patient, case_id, claim_id and reason | Open a question on one published statement. |
| POST /requests/{id}/resolve | Clinician, reply | Append one response. Preserve the original note. |
| POST /consent | Patient, granted | Change permission for suggestions. |
| POST /assistance | Governance, enabled | Apply or remove a system-wide restriction. |
| POST /results/{id}/advance | Laboratory, version and target | Advance one eligible report stage. |
| POST /results/{id}/acknowledge | Clinician, version | Record awareness of a verified urgent exercise. |

## Recovery rules

A 401 ends the local session. A 403 rejects the role, origin or request token. A 404 can mean a missing signed statement. On 409 reload and compare the current revision before acting again. For 413 or 415 check the request size and JSON encoding. For 422 check types, required fields and text limits. A 429 requires a pause before the next local passphrase attempt. A lost connection after a write leaves the outcome uncertain. Check current state before retrying.

The default role picker is for private rehearsals. In locked mode the server compares salted scrypt hashes and limits attempts per role within the current process. Local sessions expire after 30 minutes. Multiple tabs share the role cookie. Test two users with separate browser contexts.

