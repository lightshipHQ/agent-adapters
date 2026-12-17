"""HTTP calls for a hosted platform. This file does not import Harbor."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from typing import Any

PLATFORM = "__PLATFORM__"


def _request(
    method: str,
    url: str,
    token: str | None,
    payload: dict[str, Any] | None = None,
    timeout: float = 30,
) -> tuple[int, dict[str, Any]]:
    data = None if payload is None else json.dumps(payload).encode()
    headers = {"Accept": "application/json"}
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode()
            return response.status, json.loads(raw) if raw else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode(errors="replace")
        try:
            body = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            body = {"error": raw[:200]}
        return exc.code, body


def _env(name: str) -> str:
    return os.environ.get(name, "").strip()


def execute_turn(*, message: str, session_object: str, timeout_sec: float) -> str:
    """Call the hosted platform and return the assistant message."""
    api_base = _env("DEVREV_API_BASE") or _env("PLATFORM_API_BASE")
    token = _env("DEVREV_API_TOKEN") or _env("PLATFORM_API_TOKEN")
    agent_id = _env("DEVREV_AGENT_ID") or _env("PLATFORM_AGENT_ID")
    webhook_id = _env("DEVREV_WEBHOOK_ID") or _env("PLATFORM_WEBHOOK_ID")
    waiter = (_env("WAITER_BASE_URL") or "http://127.0.0.1:8787").rstrip("/")
    callback = (_env("CALLBACK_METHOD") or "webhook_tunnel").strip()
    if not api_base or not token or not agent_id:
        raise RuntimeError("Platform API base, token, and agent id must be set in the env file.")

    if PLATFORM == "devrev" or callback == "webhook_tunnel":
        status, _ = _request("POST", f"{waiter}/waiters/register", None, {"session_object": session_object}, timeout=30)
        if status >= 400:
            raise RuntimeError(f"Webhook waiter rejected registration ({status}).")

    if PLATFORM == "devrev":
        payload = {
            "agent": agent_id,
            "event": {"input_message": {"message": message}},
            "session_object": session_object,
            "target": "webhook_target",
            "webhook_target": {"webhook": webhook_id},
            "client_metadata": {"session_object": session_object},
        }
        status, _ = _request("POST", f"{api_base.rstrip('/')}/ai-agents.events.execute-async", token, payload, timeout=60)
        if status >= 400 and status != 429:
            status, _ = _request(
                "POST",
                f"{api_base.rstrip('/')}/internal/ai-agents.events.execute-async",
                token,
                payload,
                timeout=60,
            )
        if status >= 400:
            raise RuntimeError(f"Platform rejected the turn ({status}).")
        status, body = _request(
            "GET",
            f"{waiter}/waiters/{session_object}/result?timeout_sec={timeout_sec}",
            None,
            timeout=timeout_sec + 30,
        )
        if status == 408:
            raise TimeoutError(f"Timed out waiting for the platform session {session_object}.")
        if status >= 400:
            raise RuntimeError(f"Webhook waiter failed ({status}).")
        result = body.get("result") or {}
        if body.get("status") == "error" or result.get("kind") == "error":
            raise RuntimeError("Hosted platform returned an error for this turn.")
        text = result.get("message") or ""
    else:
        payload = {"agent": agent_id, "message": message, "session_object": session_object}
        status, body = _request("POST", f"{api_base.rstrip('/')}/v1/runs", token, payload, timeout=60)
        if status >= 400:
            raise RuntimeError(f"Platform rejected the turn ({status}).")
        if callback == "webhook_tunnel":
            status, body = _request(
                "GET",
                f"{waiter}/waiters/{session_object}/result?timeout_sec={timeout_sec}",
                None,
                timeout=timeout_sec + 30,
            )
            if status == 408:
                raise TimeoutError(f"Timed out waiting for the platform session {session_object}.")
            if status >= 400:
                raise RuntimeError(f"Webhook waiter failed ({status}).")
            result = body.get("result") or {}
            if body.get("status") == "error" or result.get("kind") == "error":
                raise RuntimeError("Hosted platform returned an error for this turn.")
            text = result.get("message") or ""
        else:
            text = str(body.get("message") or "")

    if not str(text).strip():
        raise RuntimeError("Hosted platform returned an empty message.")
    return text
