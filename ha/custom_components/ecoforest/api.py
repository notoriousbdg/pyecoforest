"""Minimal async client for the Ecoforest recepcion_datos_4.cgi API."""

from __future__ import annotations

import asyncio
from http import HTTPStatus
import logging
import re
from typing import Any
from urllib.parse import urlencode

import aiohttp

from .const import (
    MAX_POWER,
    MAX_TEMPERATURE,
    MIN_POWER,
    MIN_TEMPERATURE,
    OP_SET_CALENDAR,
    OP_SET_POWER,
    OP_SET_STATE,
    OP_SET_TEMPERATURE,
    URL_CGI,
)

_LOGGER = logging.getLogger(__name__)

_TIMEOUT = aiohttp.ClientTimeout(total=60, connect=10)
_RESULT_CODE = re.compile(r"^\s*(-?\d+)")


class EcoforestError(Exception):
    """Base error."""


class EcoforestConnectionError(EcoforestError):
    """The stove could not be reached."""


class EcoforestAuthError(EcoforestError):
    """The stove rejected the credentials."""


class EcoforestOperationError(EcoforestError):
    """The stove answered but reported the operation as failed or unsupported."""


def normalize_host(host: str) -> str:
    """Return the host as a base URL."""
    host = host.strip().rstrip("/")
    if not host.startswith(("http://", "https://")):
        host = f"http://{host}"
    return host


def parse_response(text: str) -> tuple[dict[str, str], int | None]:
    """Parse a CGI reply into key/values and the trailing result code.

    Replies look like ``error_x=0\\nkey=value\\n key2=value\\n0``. Keys may carry
    leading spaces and ``error*`` lines are debug noise.
    """
    values: dict[str, str] = {}
    code: int | None = None
    for line in text.split("\n"):
        if "=" in line:
            key, _, value = line.partition("=")
            key = key.strip()
            if not key or key.startswith("error"):
                continue
            values[key] = value.strip()
        elif match := _RESULT_CODE.match(line):
            code = int(match.group(1))
    return values, code


def to_float(value: str | None) -> float | None:
    """Convert a stove value to float, None for placeholders such as ---.-."""
    if value is None:
        return None
    try:
        return float(value)
    except ValueError:
        return None


def to_int(value: str | None) -> int | None:
    """Convert a stove value to int."""
    number = to_float(value)
    return None if number is None else int(number)


class EcoforestClient:
    """Talk to an Ecoforest stove."""

    def __init__(
        self,
        host: str,
        username: str,
        password: str,
        session: aiohttp.ClientSession,
    ) -> None:
        self._url = f"{normalize_host(host)}{URL_CGI}"
        self._auth = aiohttp.BasicAuth(username, password)
        self._session = session
        # The stove's thttpd is single threaded; never send concurrent requests.
        self._lock = asyncio.Lock()

    async def request(
        self, op: int, params: dict[str, Any] | None = None, raw: str | None = None
    ) -> dict[str, str]:
        """Run an operation and return its values, raising if it failed."""
        body = f"idOperacion={op}"
        if params:
            body += "&" + urlencode(params)
        if raw is not None:
            body += "&" + raw

        _LOGGER.debug("POST %s %s", self._url, body)
        async with self._lock:
            try:
                async with self._session.post(
                    self._url,
                    data=body,
                    auth=self._auth,
                    headers={"Content-Type": "application/x-www-form-urlencoded"},
                    timeout=_TIMEOUT,
                ) as resp:
                    if resp.status in (HTTPStatus.UNAUTHORIZED, HTTPStatus.FORBIDDEN):
                        raise EcoforestAuthError(f"HTTP {resp.status}")
                    resp.raise_for_status()
                    text = await resp.text(errors="replace")
            except (aiohttp.ClientError, TimeoutError) as err:
                raise EcoforestConnectionError(
                    f"Error communicating with stove: {err!r}"
                ) from err

        values, code = parse_response(text)
        _LOGGER.debug("Reply to %s: %s (code %s)", op, values, code)
        if code != 0:
            raise EcoforestOperationError(f"Operation {op} returned code {code}")
        return values

    async def set_state(self, on: bool) -> None:
        """Turn the stove on or off."""
        await self.request(OP_SET_STATE, {"on_off": 1 if on else 0})

    async def set_power(self, power: int) -> None:
        """Set the power level."""
        if not MIN_POWER <= power <= MAX_POWER:
            raise ValueError(f"Power {power} out of range")
        await self.request(OP_SET_POWER, {"potencia": power})

    async def set_temperature(self, temperature: float) -> None:
        """Set the room temperature setpoint."""
        if not MIN_TEMPERATURE <= temperature <= MAX_TEMPERATURE:
            raise ValueError(f"Temperature {temperature} out of range")
        await self.request(OP_SET_TEMPERATURE, {"temperatura": f"{temperature:.1f}"})

    async def set_calendar(self, enabled: bool) -> None:
        """Enable or disable the stove's weekly schedule."""
        await self.request(OP_SET_CALENDAR, raw="1" if enabled else "0")
