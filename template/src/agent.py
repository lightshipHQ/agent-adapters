"""Harbor agent for one hosted platform.

The platform slug is filled in when this file is written into a candidate folder.
Which agent to call on that platform comes from the env file.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any
from uuid import uuid4

from harbor.agents.base import BaseAgent
from harbor.environments.base import BaseEnvironment
from harbor.models.agent.context import AgentContext

from .runtime import PLATFORM, _env, _request, execute_turn


class HostedPlatformAgent(BaseAgent):
    def __init__(self, logs_dir: Path, *args: Any, **kwargs: Any) -> None:
        super().__init__(logs_dir, *args, **kwargs)

    @staticmethod
    def name() -> str:
        return PLATFORM

    def version(self) -> str | None:
        return "0.1.0"

    async def setup(self, environment: BaseEnvironment) -> None:
        callback = (_env("CALLBACK_METHOD") or "webhook_tunnel").strip()
        if callback != "webhook_tunnel":
            return
        waiter = (_env("WAITER_BASE_URL") or "http://127.0.0.1:8787").rstrip("/")
        status, _ = await asyncio.to_thread(_request, "GET", f"{waiter}/health", None, None, 10)
        if status >= 400:
            raise RuntimeError("Webhook waiter is not healthy.")

    async def run(self, instruction: str, environment: BaseEnvironment, context: AgentContext) -> None:
        session_object = f"harbor-{self.context_id or uuid4()}"
        timeout = float(_env("RESPONSE_TIMEOUT_SEC") or "540")
        text = await asyncio.to_thread(
            execute_turn,
            message=instruction,
            session_object=session_object,
            timeout_sec=timeout,
        )
        output = self.logs_dir / "agent_output.txt"
        output.write_text(text)
        await environment.upload_file(output, "/workspace/agent_output.txt")
        context.metadata = {
            **(context.metadata or {}),
            "platform": PLATFORM,
            "session_object": session_object,
            "assistant_chars": len(text),
        }
