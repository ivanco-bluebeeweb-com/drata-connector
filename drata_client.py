"""Thin Drata Public API REST client.

Auth model: static Bearer API Token (from Drata > Settings > API Keys). Base
URL defaults to https://public-api.drata.com but is kept configurable.
"""
from __future__ import annotations

from typing import Any

import httpx

_DEFAULT_BASE = "https://public-api.drata.com"


class DrataError(RuntimeError):
    """A safe provider-facing error; never includes credentials."""

    def __init__(self, message: str, retryable: bool = False):
        super().__init__(message)
        self.retryable = retryable


class DrataClient:
    """REST client for the Drata Public API, scoped to one account."""

    def __init__(
        self,
        api_token: str,
        base_url: str = "",
        *,
        timeout: float = 30.0,
    ):
        if not api_token:
            raise DrataError("API Token is required.")
        self.api_token = api_token
        self.base_url = (base_url or _DEFAULT_BASE).rstrip("/")
        self.timeout = timeout

    async def request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json_body: dict[str, Any] | None = None,
    ) -> tuple[Any, httpx.Response]:
        url = f"{self.base_url}{path}"
        headers = {
            "Authorization": f"Bearer {self.api_token}",
            "Accept": "application/json",
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            try:
                resp = await client.request(
                    method, url, params=params, json=json_body, headers=headers,
                )
            except httpx.TimeoutException:
                raise DrataError("Drata API request timed out.", retryable=True)
            except httpx.HTTPError as exc:
                raise DrataError(f"Network error contacting Drata: {exc}", retryable=True)

        if resp.status_code == 401:
            raise DrataError("Invalid or expired Drata API Token.")
        if resp.status_code == 403:
            raise DrataError("This API Token does not have access to this resource in Drata.")
        if resp.status_code == 404:
            raise DrataError("Not found in Drata.")
        if resp.status_code == 429:
            raise DrataError("Drata API rate limit exceeded. Try again shortly.", retryable=True)
        if resp.status_code >= 500:
            raise DrataError("Drata API is temporarily unavailable.", retryable=True)
        if resp.status_code >= 400:
            raise DrataError(f"Drata API error ({resp.status_code}): {resp.text[:300]}")

        try:
            data = resp.json() if resp.content else {}
        except ValueError:
            data = {}
        return data, resp
