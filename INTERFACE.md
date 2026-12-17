# Adapter interface

Harbor calls a `BaseAgent` subclass named `HostedPlatformAgent`.

```python
class HostedPlatformAgent(BaseAgent):
    @staticmethod
    def name() -> str: ...
    def version(self) -> str | None: ...
    async def setup(self, environment: BaseEnvironment) -> None: ...
    async def run(self, instruction, environment, context) -> None: ...
```

`name()` returns the platform slug, such as `devrev` or `elevenlabs`. `run` calls that platform and returns the assistant text. The id of the agent to call on the platform is supplied to the process for that run. It is not stored in this repository.

`adapter_metadata.json` carries `platform`, `harbor_version`, `api_version`, `auth_method` (`env`), `env_vars` (names only), `mcp_method` (`public_tunnel`), `callback_method` (`webhook_tunnel` or `none`), `capabilities`, `docs_url`, and `status` (`maintained` or `candidate`).

`runtime.py` performs the HTTP calls and does not import Harbor. `agent.py` imports Harbor and calls `runtime.py`.
