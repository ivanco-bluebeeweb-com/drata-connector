"""Drata Connector panels.

SIDEBAR CONTENT -- NO CARDS ANYWHERE, per ~/UI_INTERFACE_STANDARD.md's
"left sidebar, no decorated cards" rule (same convention as Vanta / Ping
Identity Connector's panels.py). Every section is a plain ui.Stack, stacked
vertically and left-aligned, no Card border/background/shadow. Disconnect
lives only in "App settings" (panels_settings.py). The one secondary
"App settings" button is always the LAST element at the bottom of the
sidebar.

Per Vlad's standing rule: every input carries its own label (not just a
placeholder), placeholders are contextually specific, the form container is
stretched to the full width of the left sidebar with its contents stretched
to fill it, and the sidebar carries NO instructions that duplicate the
"How do I set this up?" modal.
"""
from __future__ import annotations

from imperal_sdk import ui

import handlers as h
from app import ext


def _field(label: str, node: ui.UINode) -> ui.UINode:
    return ui.Stack(direction="v", gap=1, align="stretch", children=[
        ui.Text(label, variant="caption"),
        node,
    ])


def _settings_button() -> ui.UINode:
    return ui.Button(
        "App settings", variant="secondary", size="sm", full_width=True,
        icon="Settings", on_click=ui.Call("__panel__drata_settings"),
    )


@ext.panel("drata_sidebar", slot="left", title="Drata")
async def drata_sidebar(ctx, **kwargs) -> ui.UINode:
    connections = await h._load_connections(ctx)
    if not connections:
        return ui.Stack(direction="v", gap=3, align="stretch", children=[
            ui.Button("How do I get this?", variant="ghost", size="sm", icon="HelpCircle",
                      on_click=ui.Call("__panel__drata_connect_help")),
            ui.Form(action="connect_drata", submit_label="Connect", children=[
                _field("Account label", ui.Input(param_name="label", placeholder="Acme Corp — Production")),
                _field("API Token", ui.Input(param_name="api_token", input_type="password", placeholder="Drata Settings > API Keys")),
                _field("Base URL (optional)", ui.Input(param_name="base_url", placeholder="https://public-api.drata.com")),
            ]),
        ])
    label = connections[0].get("label") or "Drata account"
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Text(label, variant="body"),
        ui.Divider(),
        ui.Button("Compliance overview", variant="ghost", size="sm", icon="ShieldCheck", full_width=True,
                  on_click=ui.Call("__panel__drata_overview")),
        ui.Button("Monitors", variant="ghost", size="sm", icon="Activity", full_width=True,
                  on_click=ui.Call("__panel__drata_monitors")),
        ui.Button("Controls", variant="ghost", size="sm", icon="CheckSquare", full_width=True,
                  on_click=ui.Call("__panel__drata_controls")),
        ui.Button("Frameworks", variant="ghost", size="sm", icon="Layers", full_width=True,
                  on_click=ui.Call("__panel__drata_frameworks")),
        ui.Button("Personnel", variant="ghost", size="sm", icon="Users", full_width=True,
                  on_click=ui.Call("__panel__drata_personnel")),
        ui.Button("Vendors", variant="ghost", size="sm", icon="Building2", full_width=True,
                  on_click=ui.Call("__panel__drata_vendors")),
        ui.Button("Policies", variant="ghost", size="sm", icon="FileText", full_width=True,
                  on_click=ui.Call("__panel__drata_policies")),
        ui.Button("Connections", variant="ghost", size="sm", icon="Plug", full_width=True,
                  on_click=ui.Call("__panel__drata_connections_feed")),
        ui.Divider(),
        _settings_button(),
    ])


@ext.panel("drata_connect_help", slot="center", title="How do I get this?", center_overlay=True)
async def drata_connect_help(ctx, **kwargs) -> ui.UINode:
    return ui.Stack(direction="v", gap=3, align="stretch", children=[
        ui.Text("1. In Drata, go to Settings > API Keys.", variant="body"),
        ui.Text("2. Create a new API Key and copy its token immediately — Drata shows it only once.", variant="body"),
        ui.Text("3. Paste the token into the Connect form. Access is exactly what you granted this key in Drata.", variant="body"),
        ui.Text("4. Optionally set a custom Base URL if your account uses a segregated API endpoint.", variant="body"),
    ])
