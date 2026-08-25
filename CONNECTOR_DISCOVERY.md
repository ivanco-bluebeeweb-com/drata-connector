# Drata Connector — Discovery

**Prepared:** 2026-08-25
**Source:** Drata Public API (developers.drata.com), static Bearer API Token auth.

## 1. What Drata is

Drata is a Compliance Automation / GRC platform, a direct competitor to Vanta: it
continuously monitors a company's cloud/IdP/HR/ticketing integrations against control
frameworks (SOC 2, ISO 27001, HIPAA, GDPR, PCI DSS, and custom frameworks), tracks
Personnel compliance (onboarding/offboarding/security-training), a Vendor risk
inventory, and Policy documents requiring periodic employee acknowledgement.

## 2. Authentication

- **Static Bearer API Token.** A user generates a token in Drata > Settings > API Keys.
  Unlike Vanta's OAuth2 Client Credentials, there is no token exchange step — the raw
  token is sent directly as `Authorization: Bearer <token>` on every request.
- Because the token is static and long-lived (no automatic expiry/refresh), it must be
  stored encrypted at rest exactly like every other connector secret, and never echoed
  back in any entity, label, error, panel, or log.
- Access scopes are fixed at API-Key-creation time inside Drata itself; the connector
  cannot request broader access than what the user configured there.

## 3. Core resources (Tier 1)

| Resource | Description | Ops |
|---|---|---|
| Controls | Named controls mapped to one or more frameworks | list, get |
| Monitors | Automated technical checks (Drata's equivalent of Vanta's Tests) — status PASSING/FAILING/ERROR/PAUSED | list, get |
| Frameworks | SOC 2, ISO 27001, HIPAA, etc. enabled on the account | list |
| Personnel | Employees + onboarding/offboarding/security-training compliance status | list, get |
| Vendors | Third-party vendor risk records | list, get, create, update |
| Policies | Policy documents, versions, and employee acknowledgement status | list, get |
| Connections | Status of evidence-source integrations (cloud/IdP/HR feeding Drata) | list |
| Trust Center | Public trust-center page config, if enabled | get |

## 4. Pagination & errors

- REST, page/limit-style pagination (page number + page size), per Drata's published
  API reference.
- Standard HTTP status codes; 401/403 map to auth/scope errors, 429 to rate limiting.
  Exact rate-limit numbers to be reconfirmed against the live docs before write-heavy
  operations are exercised at scale.

## 5. Write operations (Tier 1/2)

- Vendors: create/update are supported (risk tier, review status, dates).
- Personnel/Controls/Monitors/Policies are largely read-only from the outside — Drata
  itself computes Monitor pass/fail from its own integrations; the connector does not
  fabricate or override a computed status.

## 6. Differences vs. Vanta Connector (already built)

- Auth model is simpler (static token vs. OAuth2 client-credentials + token refresh).
- Resource names differ (Monitors vs. Tests) but the shape of the problem — surface
  compliance status, Risk/Vendor register, Policy documents, Personnel compliance — is
  the same, so the same UI/handler pattern from Vanta Connector is reused directly.
