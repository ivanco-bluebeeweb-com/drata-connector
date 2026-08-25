# Drata Connector — UI Component Plan

Source: `UI_COMPONENT_VOCABULARY.md` + `~/UI_INTERFACE_STANDARD.md`. Only primitives
from the verified vocabulary are used below.

## Standing rules applied (binding for every screen in this plan)
- Every input carries its own visible label (via a `Text(variant="caption")` +
  input pair, never a bare placeholder).
- Placeholders are contextually specific to the exact field, never generic.
- The connect form container is stretched to the full width of the left sidebar;
  its own contents (inputs, selects, buttons) stretch to fill it (`align="stretch"`).
- The sidebar carries NO instructions duplicated from the "How do I get this?"
  modal — the modal is the only place with the credential-setup walkthrough.
- No `Card` (decorated box) anywhere in the left sidebar — plain `Stack` +
  `Divider` only.

## 1. Left sidebar (`slot="left"`)

**Not connected:**
- `Button` "How do I get this?" (ghost, opens `drata_connect_help` modal panel)
- `Form(action="connect_drata")`:
  - Label `Input` (placeholder: "Acme Corp — Production")
  - API Token `Input` (password-type)
  - Base URL `Input` (placeholder: "https://public-api.drata.com", optional/advanced)
  - Submit button "Connect"

**Connected (one or more accounts):**
- `Text` account label, `Divider`
- `Button` list (ghost, full width, left-aligned) opening each center panel:
  Compliance Overview, Monitors, Controls, Frameworks, Personnel, Vendors, Policies,
  Connections
- `Divider`
- `Button` "App settings" (secondary, always last)

## 2. Center panels (`slot="center"`, `center_overlay=True`)

- `drata_overview` — aggregated audit-readiness health report (failing monitors,
  overdue vendor reviews, personnel with outstanding items) as `Stat` cards in a
  horizontal `Stack`.
- `drata_monitors` — `DataTable` of monitors (name, status, framework) or `Empty`.
- `drata_controls` — `DataTable` of controls (name, framework, status) or `Empty`.
- `drata_frameworks` — `DataTable` of frameworks (name, control count, % complete).
- `drata_personnel` — `DataTable` of personnel (name, email, compliance status).
- `drata_vendors` — `DataTable` of vendors (name, risk tier, status, review dates).
- `drata_policies` — `DataTable` of policies (name, version, status).
- `drata_connections` — `DataTable` of evidence-source connection statuses.
- `drata_connect_help` — modal: step-by-step API Key creation walkthrough (the ONLY
  place with these instructions).

## 3. Settings panel (`slot="center"`, title "Drata settings")

- List of connected accounts with a "Disconnect" (`destructive`) button per row.
