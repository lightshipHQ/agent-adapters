# devrev

Harbor calls `devrev.agent:HostedPlatformAgent`. The class calls DevRev's execute-async API and waits for the webhook reply.

Which DevRev agent to call, such as cx-8, is `DEVREV_AGENT_ID` in the env file. The API base and token are `DEVREV_API_BASE` and `DEVREV_API_TOKEN`. `DEVREV_WEBHOOK_ID` is the webhook that receives the reply.

The webhook listens on port 8787. The MCP gateway listens on port 8790. Both are reached through a public tunnel when DevRev is not on this machine. The adapter records those hostnames from the env file and does not contain their values.
