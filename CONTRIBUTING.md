# Contributing

A new platform is a pull request that adds `adapters/<platform>/`.

1. Create the parent folders if this is a fresh checkout, then branch from `main`.
2. Copy `template/` to `adapters/<platform>/` and fill it in from that platform's public docs. `name()` returns the platform slug. `runtime.py` must not import Harbor.
3. Set `adapter_metadata.json`: `harbor_version`, `auth_method` `env`, `mcp_method` `public_tunnel`, and `callback_method` `webhook_tunnel` or `none`. `env_vars` lists names only.
4. Run `python harness/verify_adapter.py adapters/<platform>` on Python 3.12. It must print `passed`.
5. Open the pull request. Do not include API tokens, env files, private docs, or real task text.

The review steps are in [docs/promotion.md](docs/promotion.md). A local run can use the package while the pull request is open. Merging is a review decision.

Do not push to the default branch.
