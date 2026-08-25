# Drata Connector — Preparation

**Prepared:** 2026-08-25
**Scope:** Tier 1 (Controls/Monitors/Frameworks/Personnel/Vendors read+key writes) +
Tier 2 (Policies/Connections/Trust Center read, aggregated audit report) — maximum
practical functionality against Drata's public API, per the user's standing "maximum
functionality" instruction for every new app.

## 1. Product outcome

Drata Connector lets an authorized Imperal user connect one or more Drata accounts
(BYOK static API Token), inspect real-time compliance posture (Monitors, Controls,
Frameworks), manage the Vendor risk inventory, review Personnel compliance and Policy
acknowledgement status, and get an aggregated audit-readiness health report — all
without leaving the chat. Drata remains the system of record.

## 2. Connection architecture

- **Model:** BYOK, per Imperal account, multi-connection JSON secret
  (`drata_connections`).
- **Secret shape:** each record = `{connection_id, label, api_token, base_url}`
  (base_url defaults to `https://public-api.drata.com`).
- **Auth:** static Bearer token sent on every request — no exchange/refresh step.
- **No secret echo:** api_token is never returned in entities, labels, errors, panels,
  or logs.
- **Verification:** `connect_drata` performs a bounded single-page call (e.g. to
  Frameworks or Controls) before persisting the connection.

## 3. Provider client

`drata_client.py` is the single HTTP boundary. It:

1. holds no long-lived state beyond the token/base_url passed at construction;
2. builds Bearer authorization headers;
3. maps status codes into safe, user-facing structured errors (`DrataError`), marking
   429/5xx as retryable;
4. never logs or raises the raw token in any exception message.

## 4. Tiering

- **Tier 1:** connect/disconnect/list connections; Monitors (list/get); Controls
  (list/get); Frameworks (list); Personnel (list/get); Vendors (list/get/create/update).
- **Tier 2:** Policies (list/get); Connections/evidence-source status (list); aggregated
  `audit_compliance_posture` health report (failing monitors, overdue vendor reviews,
  personnel with outstanding training/offboarding items).

## 5. UI

Built alongside the code per `UI_COMPONENT_PLAN.md`, mirroring the confirmed-working
Vanta Connector / Ping Identity Connector pattern: no cards in the left sidebar, every
input has a visible label, the connect form stretches to the sidebar's full width, and
the "How do I get this?" modal is the only place with setup instructions.

## 6. Deployment

Public GitHub repo → `developer.create_app` (category `productivity`, no dedicated GRC
category exists on the platform catalog yet) → `imperal validate`/`build` → `deploy_app`
→ `save_pricing` (fixed platform scale, retry once if the known silent-mismatch bug
hits) → `submit_for_review`.
