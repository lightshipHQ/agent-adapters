# Agent adapters

Packages that let a local Harbor 0.28 run call a hosted platform. One package is one platform, such as DevRev or ElevenLabs. The agent to call on that platform is chosen for the run. It is not a separate package, and this repository does not store it.

Reviewed packages are on the default branch. A platform that is not here yet is added from [`template/`](template/) through a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Packages

| Platform | Import | Harbor | Status |
|---|---|---|---|
| [devrev](adapters/devrev/) | `devrev.agent:HostedPlatformAgent` | 0.28 | maintained |

## Layout

```text
adapters/<platform>/
  pyproject.toml
  README.md
  adapter_metadata.json
  src/<platform>/agent.py      # Harbor BaseAgent
  src/<platform>/runtime.py    # HTTP calls, no Harbor import
template/                      # starting point for a new platform
harness/verify_adapter.py      # static check
```

`adapter_metadata.json` names the platform, the Harbor version, and the environment variable names. It does not contain secret values. API tokens stay outside this repository.

## Check

Requires Python 3.12.

```sh
python harness/verify_adapter.py adapters/devrev
```

The command prints `passed` or `failed`. It does not print credentials and it does not call the platform.

## License

[Apache-2.0](LICENSE).
