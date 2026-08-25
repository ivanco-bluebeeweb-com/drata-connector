"""Drata Connector -- center panels for Overview/Monitors/Controls/Frameworks/Personnel/Vendors/Policies/Connections."""
from __future__ import annotations

from imperal_sdk import ui

import handlers as h
from app import ext


def _table_or_empty(rows, columns, empty_message, empty_icon):
    if not rows:
        return ui.Empty(message=empty_message, icon=empty_icon)
    return ui.DataTable(rows=rows, columns=columns)


@ext.panel("drata_overview", slot="center", title="Compliance overview", center_overlay=True)
async def drata_overview(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Empty(message="Nothing to show here", icon="ShieldCheck")
    from schemas import ConnectionRefParams
    result = await h.audit_compliance_posture(ctx, ConnectionRefParams(connection_id=connections[0].get("id", "")))
    if not result.success:
        return ui.Alert(type="error", message=f"Could not load compliance overview: {result.error}")
    d = result.data
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Compliance overview", level=2),
        ui.Stack(direction="h", gap=4, align="stretch", children=[
            ui.Stat(label="Failing monitors", value=str(d.failing_monitors)),
            ui.Stat(label="Overdue vendor reviews", value=str(d.overdue_vendor_reviews)),
            ui.Stat(label="Personnel with open items", value=str(d.personnel_with_open_items)),
            ui.Stat(label="Frameworks tracked", value=str(d.framework_count)),
        ]),
    ])


@ext.panel("drata_monitors", slot="center", title="Monitors", center_overlay=True)
async def drata_monitors(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Empty(message="Nothing to show here", icon="Activity")
    from schemas import ListMonitorsParams
    result = await h.list_monitors(ctx, ListMonitorsParams(connection_id=connections[0].get("id", "")))
    if not result.success:
        return ui.Alert(type="error", message=f"Could not load monitors: {result.error}")
    rows = [{"name": m.name, "status": m.status, "frameworks": m.frameworks, "last_checked": m.last_checked} for m in result.data.monitors]
    columns = [
        ui.DataColumn(key="name", label="Monitor"),
        ui.DataColumn(key="status", label="Status"),
        ui.DataColumn(key="frameworks", label="Frameworks"),
        ui.DataColumn(key="last_checked", label="Last checked"),
    ]
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Monitors", level=2),
        _table_or_empty(rows, columns, "No monitors found", "Activity"),
    ])


@ext.panel("drata_controls", slot="center", title="Controls", center_overlay=True)
async def drata_controls(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Empty(message="Nothing to show here", icon="CheckSquare")
    from schemas import ListControlsParams
    result = await h.list_controls(ctx, ListControlsParams(connection_id=connections[0].get("id", "")))
    if not result.success:
        return ui.Alert(type="error", message=f"Could not load controls: {result.error}")
    rows = [{"name": c.name, "frameworks": c.frameworks, "status": c.status} for c in result.data.controls]
    columns = [
        ui.DataColumn(key="name", label="Control"),
        ui.DataColumn(key="frameworks", label="Frameworks"),
        ui.DataColumn(key="status", label="Status"),
    ]
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Controls", level=2),
        _table_or_empty(rows, columns, "No controls found", "CheckSquare"),
    ])


@ext.panel("drata_frameworks", slot="center", title="Frameworks", center_overlay=True)
async def drata_frameworks(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Empty(message="Nothing to show here", icon="Layers")
    from schemas import ListFrameworksParams
    result = await h.list_frameworks(ctx, ListFrameworksParams(connection_id=connections[0].get("id", "")))
    if not result.success:
        return ui.Alert(type="error", message=f"Could not load frameworks: {result.error}")
    rows = [{"name": f.name, "controls": str(f.control_count), "percent": f"{f.percent_complete}%"} for f in result.data.frameworks]
    columns = [
        ui.DataColumn(key="name", label="Framework"),
        ui.DataColumn(key="controls", label="Controls"),
        ui.DataColumn(key="percent", label="% complete"),
    ]
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Frameworks", level=2),
        _table_or_empty(rows, columns, "No frameworks found", "Layers"),
    ])


@ext.panel("drata_personnel", slot="center", title="Personnel", center_overlay=True)
async def drata_personnel(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Empty(message="Nothing to show here", icon="Users")
    from schemas import ListPersonnelParams
    result = await h.list_personnel(ctx, ListPersonnelParams(connection_id=connections[0].get("id", "")))
    if not result.success:
        return ui.Alert(type="error", message=f"Could not load personnel: {result.error}")
    rows = [{"name": p.full_name, "email": p.email, "status": p.employment_status,
             "onboarded": "Yes" if p.onboarded else "No",
             "training": "Yes" if p.training_compliant else "No"} for p in result.data.personnel]
    columns = [
        ui.DataColumn(key="name", label="Name"),
        ui.DataColumn(key="email", label="Email"),
        ui.DataColumn(key="status", label="Employment status"),
        ui.DataColumn(key="onboarded", label="Onboarded"),
        ui.DataColumn(key="training", label="Training compliant"),
    ]
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Personnel", level=2),
        _table_or_empty(rows, columns, "No personnel found", "Users"),
    ])


@ext.panel("drata_vendors", slot="center", title="Vendors", center_overlay=True)
async def drata_vendors(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Empty(message="Nothing to show here", icon="Building2")
    from schemas import ListVendorsParams
    result = await h.list_vendors(ctx, ListVendorsParams(connection_id=connections[0].get("id", "")))
    if not result.success:
        return ui.Alert(type="error", message=f"Could not load vendors: {result.error}")
    rows = [{"name": v.name, "risk_tier": v.risk_tier, "status": v.status, "last_review": v.last_review_date} for v in result.data.vendors]
    columns = [
        ui.DataColumn(key="name", label="Vendor"),
        ui.DataColumn(key="risk_tier", label="Risk tier"),
        ui.DataColumn(key="status", label="Status"),
        ui.DataColumn(key="last_review", label="Last review"),
    ]
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Vendors", level=2),
        _table_or_empty(rows, columns, "No vendors found", "Building2"),
    ])


@ext.panel("drata_policies", slot="center", title="Policies", center_overlay=True)
async def drata_policies(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Empty(message="Nothing to show here", icon="FileText")
    from schemas import ListPoliciesParams
    result = await h.list_policies(ctx, ListPoliciesParams(connection_id=connections[0].get("id", "")))
    if not result.success:
        return ui.Alert(type="error", message=f"Could not load policies: {result.error}")
    rows = [{"name": p.name, "version": p.version, "status": p.status, "updated": p.last_updated} for p in result.data.policies]
    columns = [
        ui.DataColumn(key="name", label="Policy"),
        ui.DataColumn(key="version", label="Version"),
        ui.DataColumn(key="status", label="Status"),
        ui.DataColumn(key="updated", label="Last updated"),
    ]
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Policies", level=2),
        _table_or_empty(rows, columns, "No policies found", "FileText"),
    ])


@ext.panel("drata_connections_feed", slot="center", title="Connections", center_overlay=True)
async def drata_connections_feed(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Empty(message="Nothing to show here", icon="Plug")
    from schemas import ListConnectionsFeedParams
    result = await h.list_connections_feed(ctx, ListConnectionsFeedParams(connection_id=connections[0].get("id", "")))
    if not result.success:
        return ui.Alert(type="error", message=f"Could not load connections: {result.error}")
    rows = [{"name": c.name, "type": c.connection_type, "status": c.status} for c in result.data.connections]
    columns = [
        ui.DataColumn(key="name", label="Connection"),
        ui.DataColumn(key="type", label="Type"),
        ui.DataColumn(key="status", label="Status"),
    ]
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Evidence-source connections", level=2),
        _table_or_empty(rows, columns, "No connections found", "Plug"),
    ])
