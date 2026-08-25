"""Drata Connector extension declaration.

Drata is a Compliance Automation / GRC platform: continuous monitoring of
control frameworks (SOC 2, ISO 27001, HIPAA, GDPR, PCI DSS, custom), Personnel
compliance tracking, a Vendor risk inventory and Policy documents, exposed
through the Drata Public API (public-api.drata.com) via a static Bearer API
Token.
"""
from __future__ import annotations

from imperal_sdk import ChatExtension, Extension

ext = Extension(
    "drata-connector",
    version="0.1.0",
    display_name="Drata",
    description=(
        "Connect your own Drata account (static API Token) to monitor "
        "compliance Monitors/Controls/Frameworks, manage the Vendor risk "
        "inventory, review Personnel compliance and Policy acknowledgement "
        "status, and get an aggregated audit-readiness health report."
    ),
    icon="icon.svg",
    capabilities=["drata:read", "drata:write"],
    actions_explicit=True,
    system=False,
)

chat = ChatExtension(
    ext,
    tool_name="drata",
    description=(
        "Drata Connector — manage compliance Monitors, Controls, "
        "Frameworks, Personnel, Vendors, Policies and Connections for a "
        "Drata account."
    ),
)

ext.secret(
    "drata_connections",
    "JSON list of connected Drata accounts and encrypted API Tokens. Managed only through connect_drata and disconnect_drata.",
    required=True,
    write_mode="both",
    max_bytes=65536,
    rotation_hint_days=90,
)(lambda: None)


@ext.health_check
async def health_check(ctx) -> dict:
    """Report whether at least one Drata account connection is saved."""
    import json

    raw = await ctx.secrets.get("drata_connections")
    connections = []
    if raw:
        try:
            connections = json.loads(raw)
        except (TypeError, ValueError):
            connections = []
    return {
        "healthy": True,
        "connected": len(connections) > 0,
        "connection_count": len(connections),
    }
