# Agent adapters

Adapters that let a local Harbor run call a hosted platform. One package is one platform. The agent to call on that platform is a value in the env file, not a separate package.

The first package is `devrev`.

```text
adapters/<platform>/
  pyproject.toml
  README.md
  adapter_metadata.json
  src/<platform>/agent.py
  src/<platform>/runtime.py
```

Harbor loads `module.path:ClassName`. For these packages that path is `<platform>.agent:HostedPlatformAgent`.

A missing platform is written from `template/` and opened as a pull request. Reviewed packages stay on the default branch. This repo does not hold API tokens, task text, or a local env file.
