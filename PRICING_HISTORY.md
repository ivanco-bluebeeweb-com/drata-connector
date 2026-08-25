# Pricing History — Drata Connector

## 2026-08-25 — initial pricing (build → deploy → save_pricing → submit_for_review)

Same pattern as Vanta/Ping Identity/Okta/MuleSoft this build cycle: pricing set
via `developer.save_pricing` BEFORE `submit_for_review`, per the standing rule
("ты не выставила прайсинги на функции перед заливом на платформу... это
должно быть частью дефолтного поведения всегда для всех приложений и для
всех сессий").

This time `save_pricing` succeeded on the **first** call — `manifest_json`
came back populated with `pricing_model: "per_action"` and every tool price
present. No retry needed (unlike Vanta/Okta/MuleSoft/Ping Identity, which all
hit the known silent-mismatch bug, task #2260).

**First deploy attempt was REJECTED (15/20 checks)** — `ui.Input(input_type="password", ...)`
is not a valid kwarg for `ui.Input` (only `on_submit`, `param_name`,
`placeholder`, `value` are accepted). Fixed by dropping `input_type` entirely
(matches Vanta/Ping Identity's own `ui.Input` calls, which never pass
`input_type` either — there is no password-masking variant in the current DUI
vocabulary). Re-validated 0 errors, redeployed clean (20/21, only warning is
the expected missing `@ext.on_install`).

**Category note:** same as Vanta — `category="grc"` does not exist in the
platform's category catalog yet; filed under `productivity` to match the
Middesk/Vanta precedent.

**Prices — fixed platform scale {0, 8, 16, 20, 40, 60}, no exceptions, no
markup:**

| Цена | Функции |
|---|---|
| 0 | `connect_drata`, `disconnect_drata`, `list_connections` (настройка доступа, не операция с Drata API) |
| 8 | `list_monitors`, `get_monitor`, `list_controls`, `get_control`, `list_frameworks`, `list_connections_feed` (лёгкие read-операции) |
| 16 | `list_personnel`, `get_personnel`, `list_vendors`, `get_vendor`, `list_policies`, `get_policy` (более тяжёлые/детальные read-операции) |
| 20 | `create_vendor`, `update_vendor` (write-операции) |
| 40 | `audit_compliance_posture` (агрегированный отчёт по нескольким источникам) |
