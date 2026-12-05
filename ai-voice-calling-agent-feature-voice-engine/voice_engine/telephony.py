"""
Exotel telephony integration.

Supports:
  - Initiating outbound calls (Connect Two Numbers API)
  - Connecting a customer to an IVR / voice-bot flow
  - Receiving and validating webhook call-status events
  - Async HTTP client with retry logic

Exotel API base  : https://api.exotel.com/v1/Accounts/{sid}
Auth             : HTTP Basic  (api_key : api_token)
Docs             : https://developer.exotel.com/docs/call-support/call-features/outgoing-calls
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
from urllib.parse import urlencode

import httpx

logger = logging.getLogger(__name__)

EXOTEL_API_BASE = "https://api.exotel.com/v1/Accounts/{account_sid}"


class CallStatus(str, Enum):
    QUEUED      = "queued"
    INITIATED   = "initiated"
    RINGING     = "ringing"
    IN_PROGRESS = "in-progress"
    COMPLETED   = "completed"
    BUSY        = "busy"
    NO_ANSWER   = "no-answer"
    FAILED      = "failed"
    CANCELED    = "canceled"


@dataclass
class CallResult:
    call_sid: str
    status: str
    from_number: str
    to_number: str
    caller_id: str
    date_created: Optional[str] = None
    raw_response: dict = field(default_factory=dict)

    @property
    def success(self) -> bool:
        return self.status in (
            CallStatus.QUEUED, CallStatus.INITIATED,
            CallStatus.RINGING, CallStatus.IN_PROGRESS,
        )


@dataclass
class CallStatusEvent:
    call_sid: str
    status: str
    from_number: str
    to_number: str
    caller_id: str
    duration: Optional[str] = None
    recording_url: Optional[str] = None
    direction: Optional[str] = None
    raw_payload: dict = field(default_factory=dict)

class ExotelClient:
    """Async Exotel telephony client."""

    def __init__(self, api_key, api_token, account_sid, exophone,
                 timeout=15.0, max_retries=2):
        self._api_key = api_key
        self._api_token = api_token
        self._account_sid = account_sid
        self.exophone = exophone
        self._timeout = timeout
        self._max_retries = max_retries
        self._base_url = EXOTEL_API_BASE.format(account_sid=account_sid)

    async def call(self, agent_number, customer_number,
                   status_callback_url=None, status_callback_events=None,
                   time_limit=3600, time_out=30, record=False):
        params = {
            "From": agent_number, "To": customer_number,
            "CallerId": self.exophone, "TimeLimit": str(time_limit),
            "TimeOut": str(time_out), "Record": "true" if record else "false",
        }
        if status_callback_url:
            params["StatusCallback"] = status_callback_url
        if status_callback_events:
            params["StatusCallbackEvents[]"] = status_callback_events
        url = self._base_url + "/Calls/connect.json"
        resp = await self._post(url, params)
        return self._parse_call_response(resp)

    async def call_with_flow(self, customer_number, flow_url,
                             status_callback_url=None, time_out=30, time_limit=3600):
        params = {
            "From": customer_number, "CallerId": self.exophone,
            "Url": flow_url, "TimeLimit": str(time_limit), "TimeOut": str(time_out),
        }
        if status_callback_url:
            params["StatusCallback"] = status_callback_url
        url = self._base_url + "/Calls/connect.json"
        resp = await self._post(url, params)
        return self._parse_call_response(resp)

    async def get_call_details(self, call_sid):
        url = self._base_url + f"/Calls/{call_sid}.json"
        async with httpx.AsyncClient(auth=(self._api_key, self._api_token),
                                     timeout=self._timeout) as client:
            resp = await client.get(url)
        resp.raise_for_status()
        return resp.json()

    @staticmethod
    def parse_status_webhook(form_data):
        return CallStatusEvent(
            call_sid=form_data.get("CallSid", ""),
            status=form_data.get("Status", ""),
            from_number=form_data.get("From", ""),
            to_number=form_data.get("To", ""),
            caller_id=form_data.get("CallerId", ""),
            duration=form_data.get("Duration"),
            recording_url=form_data.get("RecordingUrl"),
            direction=form_data.get("Direction"),
            raw_payload=dict(form_data),
        )

    @staticmethod
    def verify_webhook_signature(raw_body, signature_header, api_token, url):
        try:
            params = {}
            for pair in raw_body.decode().split("&"):
                if "=" in pair:
                    k, v = pair.split("=", 1)
                    params[k] = v
            s = url + "".join(f"{k}{v}" for k, v in sorted(params.items()))
            expected = base64.b64encode(
                hmac.new(api_token.encode(), s.encode(), hashlib.sha1).digest()
            ).decode()
            return hmac.compare_digest(expected, signature_header)
        except Exception:
            return False

    async def _post(self, url, data):
        last_response = None
        for attempt in range(self._max_retries + 1):
            try:
                async with httpx.AsyncClient(
                    auth=(self._api_key, self._api_token),
                    timeout=self._timeout,
                ) as client:
                    response = await client.post(
                        url,
                        data=urlencode(data, doseq=True),
                        headers={"Content-Type": "application/x-www-form-urlencoded"},
                    )
                if response.status_code < 500:
                    return response
                last_response = response
                logger.warning("Exotel %d on attempt %d, retrying...",
                               response.status_code, attempt + 1)
                time.sleep(2 ** attempt)
            except httpx.RequestError as exc:
                logger.error("Exotel network error: %s", exc)
                raise ExotelError(f"Network error: {exc}") from exc
        raise ExotelError(
            f"Exotel API failed after {self._max_retries + 1} attempts: "
            f"HTTP {last_response.status_code if last_response else 'N/A'}"
        )

    @staticmethod
    def _parse_call_response(response):
        try:
            body = response.json()
        except Exception:
            body = {}
        if response.status_code not in (200, 201):
            msg = str(body) or response.text
            logger.error("Exotel API error %d: %s", response.status_code, msg)
            raise ExotelError(f"Exotel returned HTTP {response.status_code}: {msg}")
        call = body.get("Call", {})
        return CallResult(
            call_sid=call.get("Sid", ""),
            status=call.get("Status", ""),
            from_number=call.get("From", ""),
            to_number=call.get("To", ""),
            caller_id=call.get("PhoneNumberSid", ""),
            date_created=call.get("DateCreated"),
            raw_response=body,
        )


class ExotelError(Exception):
    """Raised when the Exotel API returns an error or the network fails."""
