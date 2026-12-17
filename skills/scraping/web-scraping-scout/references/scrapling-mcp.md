# Scrapling MCP

For HTTP samples, inspect the tool schema. Use `make_request` with
`impersonate="chrome"`. Check raw responses for missing fields.
Close recon sessions after sampling.

When project-local MCP setup is requested in a uv repository:

```bash
uv add --dev "scrapling[ai]"
```

For browser fetchers, install browser dependencies with `uv run scrapling install`.
Configure the agent's MCP client to launch `uv` with these arguments:

```text
["--directory", "<absolute-repo-path>", "run", "scrapling", "mcp"]
```

Use the client's supported configuration location and preserve existing servers.
Verify MCP tool discovery and a small HTTP sample before reporting setup complete.
Check the [official MCP guide](https://scrapling.readthedocs.io/en/latest/ai/mcp-server.html)
for current tools and installation requirements.
