"""Chat functions for Drata Connector (Drata Public API)."""
from __future__ import annotations

import json
import uuid

from imperal_sdk import ActionResult

import drata_client as dc
from app import chat
from schemas import (
    ComplianceAudit, ConnectDrataParams, ConnectionList, ConnectionRefParams,
    ConnectionsFeedList, ControlIdParams, ControlList, CreateVendorParams,
    DeleteResult, DisconnectDrataParams, DrataConnection, DrataControl,
    DrataEvidenceConnection, DrataFramework, DrataMonitor, DrataPersonnel,
    DrataPolicy, DrataVendor, FrameworkList, ListConnectionsFeedParams,
    ListControlsParams, ListFrameworksParams, ListMonitorsParams,
    ListPersonnelParams, ListPoliciesParams, ListVendorsParams,
    MonitorIdParams, MonitorList, NoParams, PersonnelIdParams, PersonnelList,
    PolicyIdParams, PolicyList, UpdateVendorParams, VendorIdParams,
    VendorList,
)

_SECRET_NAME = "drata_connections"


async def _load_connections(ctx) -> list[dict]:
    raw = await ctx.secrets.get(_SECRET_NAME)
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        return []
    return data if isinstance(data, list) else []


async def _save_connections(ctx, connections: list[dict]) -> None:
    await ctx.secrets.set(_SECRET_NAME, json.dumps(connections))


def _connection_entity(c: dict) -> DrataConnection:
    return DrataConnection(
        connection_id=c.get("id", ""),
        label=c.get("label") or "Drata account",
        base_url=c.get("base_url", "") or "https://public-api.drata.com",
    )


async def _resolve_connection(ctx, connection_id: str) -> dict:
    connections = await _load_connections(ctx)
    if not connections:
        raise dc.DrataError("No Drata account connected yet. Use connect_drata first.")
    if connection_id:
        for c in connections:
            if c.get("id") == connection_id:
                return c
        raise dc.DrataError(f"No connection found with id '{connection_id}'.")
    return connections[0]


def _client_for(c: dict) -> dc.DrataClient:
    return dc.DrataClient(api_token=c.get("api_token", ""), base_url=c.get("base_url", ""))


@chat.function("connect_drata", "Connect a Drata account via a static API Token, after verifying connectivity.", action_type="write", chain_callable=True, data_model=DrataConnection, event="drata-connector.connect_drata", effects=["drata.provider.connected"])
async def connect_drata(ctx, params: ConnectDrataParams) -> ActionResult:
    """Connect a Drata account via a static API Token, after verifying connectivity."""
    client = dc.DrataClient(api_token=params.api_token, base_url=params.base_url)
    try:
        await client.request("GET", "/public/frameworks", params={"page": 1, "limit": 1})
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    connections = await _load_connections(ctx)
    record = {
        "id": str(uuid.uuid4()),
        "label": params.label or "Drata account",
        "api_token": params.api_token,
        "base_url": params.base_url,
    }
    connections.append(record)
    await _save_connections(ctx, connections)
    return ActionResult.success(data=_connection_entity(record), summary="Drata connected.")


@chat.function("disconnect_drata", "Disconnect a Drata account: deletes only the saved credentials. Nothing in Drata itself is changed.", action_type="write", chain_callable=True, data_model=DeleteResult, event="drata-connector.disconnect_drata", effects=["drata.provider.disconnected"])
async def disconnect_drata(ctx, params: DisconnectDrataParams) -> ActionResult:
    """Disconnect a Drata account: deletes only the saved credentials. Nothing in Drata itself is changed."""
    connections = await _load_connections(ctx)
    remaining = [c for c in connections if c.get("id") != params.connection_id]
    deleted = len(remaining) != len(connections)
    await _save_connections(ctx, remaining)
    return ActionResult.success(data=DeleteResult(connection_id=params.connection_id, deleted=deleted), summary="Drata disconnected.")


@chat.function("list_connections", "List the connected Drata accounts.", action_type="read", chain_callable=True, data_model=ConnectionList, event="drata-connector.list_connections")
async def list_connections(ctx, params: NoParams) -> ActionResult:
    """List the connected Drata accounts."""
    connections = await _load_connections(ctx)
    return ActionResult.success(data=ConnectionList(connections=[_connection_entity(c) for c in connections]), summary="Connections listed.")


# ---- Monitors ----

def _monitor_entity(m: dict) -> DrataMonitor:
    frameworks = ", ".join(m.get("frameworkTags") or []) if isinstance(m.get("frameworkTags"), list) else str(m.get("frameworkTags", ""))
    return DrataMonitor(
        monitor_id=str(m.get("id", "")),
        name=m.get("name", ""),
        status=m.get("status", ""),
        framework=frameworks,
        last_checked=m.get("lastCheckDate", m.get("updatedAt", "")),
    )


@chat.function("list_monitors", "List Monitors (automated technical compliance checks) with their status (PASSING/FAILING/ERROR/PAUSED).", action_type="read", chain_callable=True, data_model=MonitorList, event="drata-connector.list_monitors")
async def list_monitors(ctx, params: ListMonitorsParams) -> ActionResult:
    """List Monitors (automated technical compliance checks) with their status (PASSING/FAILING/ERROR/PAUSED)."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    query: dict = {"page": params.page, "limit": params.limit}
    if params.status:
        query["status"] = params.status
    try:
        data, _ = await client.request("GET", "/public/monitors", params=query)
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    items = (data or {}).get("data", data if isinstance(data, list) else [])
    return ActionResult.success(data=MonitorList(monitors=[_monitor_entity(m) for m in items]), summary="Monitors listed.")


@chat.function("get_monitor", "Read one Monitor in full by id.", action_type="read", chain_callable=True, data_model=DrataMonitor, event="drata-connector.get_monitor")
async def get_monitor(ctx, params: MonitorIdParams) -> ActionResult:
    """Read one Monitor in full by id."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    try:
        data, _ = await client.request("GET", f"/public/monitors/{params.monitor_id}")
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    return ActionResult.success(data=_monitor_entity(data or {}), summary="Monitor retrieved.")


# ---- Controls ----

def _control_entity(ctl: dict) -> DrataControl:
    frameworks = ", ".join(ctl.get("frameworkTags") or []) if isinstance(ctl.get("frameworkTags"), list) else str(ctl.get("frameworkTags", ""))
    return DrataControl(
        control_id=str(ctl.get("id", "")),
        name=ctl.get("name", ""),
        frameworks=frameworks,
        status=ctl.get("status", ""),
    )


@chat.function("list_controls", "List Controls (named requirements mapped to one or more frameworks).", action_type="read", chain_callable=True, data_model=ControlList, event="drata-connector.list_controls")
async def list_controls(ctx, params: ListControlsParams) -> ActionResult:
    """List Controls (named requirements mapped to one or more frameworks)."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    query: dict = {"page": params.page, "limit": params.limit}
    if params.framework_tag:
        query["frameworkTag"] = params.framework_tag
    try:
        data, _ = await client.request("GET", "/public/controls", params=query)
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    items = (data or {}).get("data", data if isinstance(data, list) else [])
    return ActionResult.success(data=ControlList(controls=[_control_entity(x) for x in items]), summary="Controls listed.")


@chat.function("get_control", "Read one Control in full by id.", action_type="read", chain_callable=True, data_model=DrataControl, event="drata-connector.get_control")
async def get_control(ctx, params: ControlIdParams) -> ActionResult:
    """Read one Control in full by id."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    try:
        data, _ = await client.request("GET", f"/public/controls/{params.control_id}")
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    return ActionResult.success(data=_control_entity(data or {}), summary="Control retrieved.")


# ---- Frameworks ----

def _framework_entity(f: dict) -> DrataFramework:
    return DrataFramework(
        framework_id=f.get("frameworkTag", f.get("tag", "")),
        name=f.get("name", ""),
        control_count=len(f.get("controls") or []),
        percent_complete=f.get("percentComplete", f.get("readinessPercent", 0.0)),
    )


@chat.function("list_frameworks", "List compliance Frameworks enabled on the connected account (SOC 2, ISO 27001, HIPAA, etc.).", action_type="read", chain_callable=True, data_model=FrameworkList, event="drata-connector.list_frameworks")
async def list_frameworks(ctx, params: ListFrameworksParams) -> ActionResult:
    """List compliance Frameworks enabled on the connected account (SOC 2, ISO 27001, HIPAA, etc.)."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    try:
        data, _ = await client.request("GET", "/public/frameworks")
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    items = (data or {}).get("data", data if isinstance(data, list) else [])
    return ActionResult.success(data=FrameworkList(frameworks=[_framework_entity(f) for f in items]), summary="Frameworks listed.")


# ---- Personnel ----

def _personnel_entity(p: dict) -> DrataPersonnel:
    onboarded = bool(p.get("isOnboarded", p.get("onboardingCompliant", False)))
    training_compliant = bool(p.get("isTrainingCompliant", p.get("securityTrainingCompliant", False)))
    return DrataPersonnel(
        personnel_id=str(p.get("id", "")),
        name=(p.get("firstName", "") + " " + p.get("lastName", "")).strip(),
        email=p.get("email", ""),
        status=p.get("employmentStatus", p.get("status", "")),
        is_compliant=onboarded and training_compliant,
    )


@chat.function("list_personnel", "List Personnel (employees) with their onboarding/offboarding/security-training compliance status.", action_type="read", chain_callable=True, data_model=PersonnelList, event="drata-connector.list_personnel")
async def list_personnel(ctx, params: ListPersonnelParams) -> ActionResult:
    """List Personnel (employees) with their onboarding/offboarding/security-training compliance status."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    query: dict = {"page": params.page, "limit": params.limit}
    try:
        data, _ = await client.request("GET", "/public/personnel", params=query)
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    items = (data or {}).get("data", data if isinstance(data, list) else [])
    return ActionResult.success(data=PersonnelList(personnel=[_personnel_entity(p) for p in items]), summary="Personnel listed.")


@chat.function("get_personnel", "Read one Personnel record in full by id.", action_type="read", chain_callable=True, data_model=DrataPersonnel, event="drata-connector.get_personnel")
async def get_personnel(ctx, params: PersonnelIdParams) -> ActionResult:
    """Read one Personnel record in full by id."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    try:
        data, _ = await client.request("GET", f"/public/personnel/{params.personnel_id}")
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    return ActionResult.success(data=_personnel_entity(data or {}), summary="Personnel retrieved.")


# ---- Vendors ----

def _vendor_entity(v: dict) -> DrataVendor:
    return DrataVendor(
        vendor_id=str(v.get("id", "")),
        name=v.get("name", ""),
        risk_tier=v.get("riskLevel", v.get("riskTier", "")),
        status=v.get("status", v.get("securityReviewStatus", "")),
        category=v.get("category", ""),
        last_review_date=v.get("lastReviewDate", ""),
    )


@chat.function("list_vendors", "List Vendor risk inventory (third-party risk management) entries.", action_type="read", chain_callable=True, data_model=VendorList, event="drata-connector.list_vendors")
async def list_vendors(ctx, params: ListVendorsParams) -> ActionResult:
    """List Vendor risk inventory (third-party risk management) entries."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    query: dict = {"page": params.page, "limit": params.limit}
    try:
        data, _ = await client.request("GET", "/public/vendors", params=query)
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    items = (data or {}).get("data", data if isinstance(data, list) else [])
    return ActionResult.success(data=VendorList(vendors=[_vendor_entity(v) for v in items]), summary="Vendors listed.")


@chat.function("get_vendor", "Read one Vendor risk record in full by id.", action_type="read", chain_callable=True, data_model=DrataVendor, event="drata-connector.get_vendor")
async def get_vendor(ctx, params: VendorIdParams) -> ActionResult:
    """Read one Vendor risk record in full by id."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    try:
        data, _ = await client.request("GET", f"/public/vendors/{params.vendor_id}")
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    return ActionResult.success(data=_vendor_entity(data or {}), summary="Vendor retrieved.")


@chat.function("create_vendor", "Register a new Vendor for risk tracking.", action_type="write", chain_callable=True, data_model=DrataVendor, event="drata-connector.create_vendor", effects=["drata.vendor.created"])
async def create_vendor(ctx, params: CreateVendorParams) -> ActionResult:
    """Register a new Vendor for risk tracking."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    body = {"name": params.name}
    if params.risk_tier:
        body["riskLevel"] = params.risk_tier
    if params.description:
        body["description"] = params.description
    try:
        data, _ = await client.request("POST", "/public/vendors", json_body=body)
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    return ActionResult.success(data=_vendor_entity(data or {}), summary="Vendor created.")


@chat.function("update_vendor", "Update selected fields of an existing Vendor (risk tier, review status). Only given fields change.", action_type="write", chain_callable=True, data_model=DrataVendor, event="drata-connector.update_vendor", effects=["drata.vendor.updated"])
async def update_vendor(ctx, params: UpdateVendorParams) -> ActionResult:
    """Update selected fields of an existing Vendor (risk tier, review status). Only given fields change."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    body: dict = {}
    if params.risk_tier:
        body["riskLevel"] = params.risk_tier
    if params.status:
        body["status"] = params.status
    try:
        data, _ = await client.request("PATCH", f"/public/vendors/{params.vendor_id}", json_body=body)
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    return ActionResult.success(data=_vendor_entity(data or {}), summary="Vendor updated.")


# ---- Policies ----

def _policy_entity(p: dict) -> DrataPolicy:
    return DrataPolicy(
        policy_id=str(p.get("id", "")),
        name=p.get("name", ""),
        version=str(p.get("version", "")),
        status=p.get("status", ""),
        last_updated=p.get("updatedAt", ""),
    )


@chat.function("list_policies", "List Policy documents tracked in Drata (with review/acknowledgement status).", action_type="read", chain_callable=True, data_model=PolicyList, event="drata-connector.list_policies")
async def list_policies(ctx, params: ListPoliciesParams) -> ActionResult:
    """List Policy documents tracked in Drata (with review/acknowledgement status)."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    query: dict = {"page": params.page, "limit": params.limit}
    try:
        data, _ = await client.request("GET", "/public/policies", params=query)
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    items = (data or {}).get("data", data if isinstance(data, list) else [])
    return ActionResult.success(data=PolicyList(policies=[_policy_entity(p) for p in items]), summary="Policies listed.")


@chat.function("get_policy", "Read one Policy document in full by id.", action_type="read", chain_callable=True, data_model=DrataPolicy, event="drata-connector.get_policy")
async def get_policy(ctx, params: PolicyIdParams) -> ActionResult:
    """Read one Policy document in full by id."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    try:
        data, _ = await client.request("GET", f"/public/policies/{params.policy_id}")
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    return ActionResult.success(data=_policy_entity(data or {}), summary="Policy retrieved.")


# ---- Connections feed (evidence sources) ----

def _evidence_connection_entity(x: dict) -> DrataEvidenceConnection:
    return DrataEvidenceConnection(
        name=x.get("name", x.get("providerName", "")),
        provider=x.get("provider", x.get("connectionType", "")),
        status=x.get("status", x.get("connectionStatus", "")),
    )


@chat.function("list_connections_feed", "List Connections -- the status of evidence-source integrations (cloud/IdP/HR feeding this Drata account).", action_type="read", chain_callable=True, data_model=ConnectionsFeedList, event="drata-connector.list_connections_feed")
async def list_connections_feed(ctx, params: ListConnectionsFeedParams) -> ActionResult:
    """List Connections -- the status of evidence-source integrations (cloud/IdP/HR feeding this Drata account)."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    try:
        data, _ = await client.request("GET", "/public/connections")
    except dc.DrataError as exc:
        return ActionResult.error(str(exc), retryable=exc.retryable)
    items = (data or {}).get("data", data if isinstance(data, list) else [])
    return ActionResult.success(data=ConnectionsFeedList(connections=[_evidence_connection_entity(x) for x in items]), summary="Connections feed listed.")


# ---- Aggregated audit report ----

@chat.function("audit_compliance_posture", "Build one aggregated audit-readiness health report: failing monitors, overdue vendor reviews, and personnel with outstanding compliance items.", action_type="read", chain_callable=True, data_model=ComplianceAudit, event="drata-connector.audit_compliance_posture")
async def audit_compliance_posture(ctx, params: ConnectionRefParams) -> ActionResult:
    """Build one aggregated audit-readiness health report: failing monitors, overdue vendor reviews, and personnel with outstanding compliance items."""
    c = await _resolve_connection(ctx, params.connection_id)
    client = _client_for(c)
    failing_monitors = 0
    overdue_vendor_reviews = 0
    personnel_with_issues = 0
    framework_count = 0
    try:
        mon_data, _ = await client.request("GET", "/public/monitors", params={"page": 1, "limit": 200, "status": "FAILING"})
        failing_monitors = len((mon_data or {}).get("data", mon_data if isinstance(mon_data, list) else []))
    except dc.DrataError:
        pass
    try:
        ven_data, _ = await client.request("GET", "/public/vendors", params={"page": 1, "limit": 200})
        vendors = (ven_data or {}).get("data", ven_data if isinstance(ven_data, list) else [])
        overdue_vendor_reviews = sum(1 for v in vendors if str(v.get("status", "")).lower() in ("overdue", "expired", "needs_review"))
    except dc.DrataError:
        pass
    try:
        per_data, _ = await client.request("GET", "/public/personnel", params={"page": 1, "limit": 200})
        personnel = (per_data or {}).get("data", per_data if isinstance(per_data, list) else [])
        personnel_with_issues = sum(1 for p in personnel if not p.get("isOnboarded", True) or not p.get("isTrainingCompliant", True))
    except dc.DrataError:
        pass
    try:
        fw_data, _ = await client.request("GET", "/public/frameworks")
        framework_count = len((fw_data or {}).get("data", fw_data if isinstance(fw_data, list) else []))
    except dc.DrataError:
        pass
    return ActionResult.success(data=ComplianceAudit(
        failing_monitors=failing_monitors,
        overdue_vendor_reviews=overdue_vendor_reviews,
        noncompliant_personnel=personnel_with_issues,
        framework_count=framework_count,
    ), summary="Compliance posture audit ready.")
