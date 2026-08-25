"""Drata Connector -- App settings panel."""
from __future__ import annotations

from imperal_sdk import ui

import handlers as h
from app import ext


@ext.panel("drata_settings", slot="center", title="Drata settings", icon="Settings", center_overlay=True)
async def drata_settings(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Text("No Drata account connected yet.", variant="body")
    rows = []
    for c in connections:
        rows.append(ui.Stack(direction="h", gap=2, align="center", children=[
            ui.Text(c.get("label") or "Drata account", variant="body"),
            ui.Button("Disconnect", variant="destructive", on_click=ui.Call("disconnect_drata", {"connection_id": c.get("id", "")})),
        ]))
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Header(text="Connected accounts", level=2),
        *rows,
    ])
