# Kubernetes Agent Sandbox (MCP Server)

This directory contains the Model Context Protocol (MCP) server integration for the `k8s-agent-sandbox` SDK. 

By wrapping the Python SDK in an MCP server, OpenClaw agents receive native, stateful, and reliable tool calling (`create_sandbox`, `run_command`, `terminate_sandbox`) without needing to generate and execute raw Python boilerplates on the fly.

## File Structure

- `server.py` — The actual FastMCP server. It maintains a background process, manages the `kubectl port-forward` tunnels, and exposes the SDK methods as MCP tools.
- `SKILL.md` — The instruction manual for the AI agent. It explains the lifecycle of a sandbox (Initialize -> Execute -> Terminate) and ensures the agent cleans up after itself.
- `README.md` — This file, meant for human operators.

## Prerequisites

1. **Kubernetes Environment:** 
   - `kubectl` must be installed and authenticated to your target cluster.
   - The Agent Sandbox controller must be deployed on the target cluster.
2. **Python Dependencies:** 
   - The host system running OpenClaw needs the required Python packages.

```bash
# Install required packages on the OpenClaw node
export VERSION=main
pip install "git+https://github.com/kubernetes-sigs/agent-sandbox.git@${VERSION}#subdirectory=clients/python/agentic-sandbox-client" --upgrade --user --break-system-packages
python3 -m pip install --user --break-system-packages "mcp"
```

## Setup & Registration (OpenClaw)

To expose these tools to the OpenClaw agent, the `server.py` script must be registered as an MCP server.

**1. Update MCP Configuration:**
Add the following entry to your `~/.openclaw/workspace/config/mcporter.json` (create the file if it doesn't exist):

```json
{
  "mcpServers": {
    "k8s-sandbox": {
      "command": "python3",
      "args": [
        "/home/node/.openclaw/workspace/skills/k8s-sandbox/server.py"
      ],
      "env": {}
    }
  }
}
```
*(Note: If `kubectl` requires a specific config file, you can pass `"KUBECONFIG": "/path/to/kubeconfig"` inside the `"env"` object).*

**2. Verify Registration:**
Use the `mcporter` CLI to ensure the server starts correctly and exposes the tools:
```bash
mcporter list k8s-sandbox
```
You should see `create_sandbox`, `run_command`, and `terminate_sandbox` in the output.

**3. Restart Gateway:**
Restart the OpenClaw gateway to apply the new MCP configuration to the active LLM sessions:
```bash
openclaw gateway restart
```

## How It Works

1. When the OpenClaw Gateway starts, it launches `server.py` via standard input/output (stdio transport).
2. The FastMCP server initializes a `SandboxClient` singleton.
3. When the agent requests a sandbox, the server provisions a Pod in the cluster and keeps its ID in local memory.
4. The agent can send multiple `run_command` requests to the same `sandbox_id`.
5. The agent calls `terminate_sandbox`, which cleans up the cluster resources.

## Troubleshooting

- **"ModuleNotFoundError: No module named 'mcp'"**: The python environment running `server.py` doesn't have the dependencies. Make sure `pip install mcp` was run for the correct python runtime (e.g., the one specified in the `mcporter.json` command).
- **Agent forgets to terminate**: If you notice orphaned pods in Kubernetes, ensure `SKILL.md` is correctly placed so the agent reads the strict instruction to always call `terminate_sandbox`.
