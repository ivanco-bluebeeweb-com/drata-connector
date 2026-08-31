"""Pydantic input contracts and SDL result entities for Drata Connector."""
from __future__ import annotations

from imperal_sdk import sdl
from pydantic import BaseModel, Field


class NoParams(BaseModel):
    pass


class ConnectionRefParams(BaseModel):
    connection_id: str = Field("", description="Optional saved Drata account connection ID. Omit to use the first connected account.")


class ConnectDrataParams(BaseModel):
    label: str = Field("", description="Friendly account label, e.g. 'Acme Corp — Production'.")
    api_token: str = Field(..., description="Drata API Token, from Settings > API Keys.")
    base_url: str = Field("", description="Optional API base URL override. Defaults to https://public-api.drata.com.")


class DisconnectDrataParams(ConnectionRefParams):
    connection_id: str = Field(..., description="Saved Drata account connection ID to remove from Imperal.")


class ListMonitorsParams(ConnectionRefParams):
    status: str = Field("", description="Optional status filter: PASSING, FAILING, ERROR, PAUSED.")
    limit: int = Field(50, description="Max monitors to return per page (1-200).")
    page: int = Field(1, description="Page number, 1-based.")


class MonitorIdParams(ConnectionRefParams):
    monitor_id: str = Field(..., description="Drata monitor ID.")


class ListControlsParams(ConnectionRefParams):
    framework_tag: str = Field("", description="Optional framework tag to filter controls (e.g. SOC_2, ISO_27001).")
    limit: int = Field(50, description="Max controls to return per page (1-200).")
    page: int = Field(1, description="Page number, 1-based.")


class ControlIdParams(ConnectionRefParams):
    control_id: str = Field(..., description="Drata control ID.")


class ListFrameworksParams(ConnectionRefParams):
    pass


class ListPersonnelParams(ConnectionRefParams):
    limit: int = Field(50, description="Max personnel records to return per page (1-200).")
    page: int = Field(1, description="Page number, 1-based.")


class PersonnelIdParams(ConnectionRefParams):
    personnel_id: str = Field(..., description="Drata personnel record ID.")


class ListVendorsParams(ConnectionRefParams):
    limit: int = Field(50, description="Max vendors to return per page (1-200).")
    page: int = Field(1, description="Page number, 1-based.")


class VendorIdParams(ConnectionRefParams):
    vendor_id: str = Field(..., description="Drata vendor ID.")


class CreateVendorParams(ConnectionRefParams):
    name: str = Field(..., description="Vendor name.")
    risk_tier: str = Field("", description="Vendor risk tier, e.g. LOW, MEDIUM, HIGH, CRITICAL.")
    category: str = Field("", description="Vendor category, e.g. Cloud Infrastructure, Payment Processing.")


class UpdateVendorParams(VendorIdParams):
    risk_tier: str = Field("", description="New risk tier. Leave blank to keep unchanged.")
    status: str = Field("", description="New review status. Leave blank to keep unchanged.")


class ListPoliciesParams(ConnectionRefParams):
    limit: int = Field(50, description="Max policies to return per page (1-200).")
    page: int = Field(1, description="Page number, 1-based.")


class PolicyIdParams(ConnectionRefParams):
    policy_id: str = Field(..., description="Drata policy ID.")


class ListConnectionsFeedParams(ConnectionRefParams):
    pass


# ---- SDL entities ----

class DrataConnection(sdl.Entity):
    id: str = ""
    title: str = ""
    connection_id: str
    label: str
    base_url: str


class ConnectionList(sdl.Entity):
    id: str = ""
    title: str = ""
    connections: list[DrataConnection]


class DrataMonitor(sdl.Entity):
    id: str = ""
    title: str = ""
    monitor_id: str
    name: str
    status: str
    framework: str
    last_checked: str


class MonitorList(sdl.Entity):
    id: str = ""
    title: str = ""
    monitors: list[DrataMonitor]
    total_pages: int


class DrataControl(sdl.Entity):
    id: str = ""
    title: str = ""
    control_id: str
    name: str
    frameworks: str
    status: str


class ControlList(sdl.Entity):
    id: str = ""
    title: str = ""
    controls: list[DrataControl]
    total_pages: int


class DrataFramework(sdl.Entity):
    id: str = ""
    title: str = ""
    framework_id: str
    name: str
    control_count: int
    percent_complete: float


class FrameworkList(sdl.Entity):
    id: str = ""
    title: str = ""
    frameworks: list[DrataFramework]


class DrataPersonnel(sdl.Entity):
    id: str = ""
    title: str = ""
    personnel_id: str
    name: str
    email: str
    status: str
    is_compliant: bool


class PersonnelList(sdl.Entity):
    id: str = ""
    title: str = ""
    personnel: list[DrataPersonnel]
    total_pages: int


class DrataVendor(sdl.Entity):
    id: str = ""
    title: str = ""
    vendor_id: str
    name: str
    risk_tier: str
    status: str
    category: str = ""
    last_review_date: str = ""


class VendorList(sdl.Entity):
    id: str = ""
    title: str = ""
    vendors: list[DrataVendor]
    total_pages: int


class DrataPolicy(sdl.Entity):
    id: str = ""
    title: str = ""
    policy_id: str
    name: str
    version: str
    status: str
    last_updated: str = ""


class PolicyList(sdl.Entity):
    id: str = ""
    title: str = ""
    policies: list[DrataPolicy]
    total_pages: int


class DrataEvidenceConnection(sdl.Entity):
    id: str = ""
    title: str = ""
    name: str
    provider: str
    status: str


class ConnectionsFeedList(sdl.Entity):
    id: str = ""
    title: str = ""
    connections: list[DrataEvidenceConnection]


class ComplianceAudit(sdl.Entity):
    id: str = ""
    title: str = ""
    failing_monitors: int
    overdue_vendor_reviews: int
    noncompliant_personnel: int
    framework_count: int


class DeleteResult(sdl.Entity):
    id: str = ""
    title: str = ""
    connection_id: str
    deleted: bool
