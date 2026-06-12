---
name: "k8s-agent-sandbox-mcp"
description: "An MCP server skill for managing Kubernetes sandboxes. Enables creating, executing commands, and terminating instances via the k8s_agent_sandbox client."
---

# Kubernetes Agent Sandbox Manager (MCP)

Use this skill when a task requires running code, executing untrusted scripts, or performing heavy parallel workloads in an isolated Kubernetes environment.

This skill relies on a local MCP server that manages the `k8s-agent-sandbox` SDK under the hood.

## Architecture & State
Unlike basic shell execution, this sandbox is **stateful**.
When you create a sandbox, a persistent Kubernetes Pod is provisioned. You can run multiple sequential commands in the same sandbox (e.g., install a package, then run a script).

**Authentication Note:** Ensure the environment running the OpenClaw Gateway has a valid `~/.kube/config` or an in-cluster ServiceAccount token with permissions to manage `SandboxClaim` resources. If you use a custom `kubeconfig` location, export `KUBECONFIG=/path/to/config` before running the installation script.

## Available MCP Tools

Once the MCP server is registered, you should have access to the following tools directly in your tool-calling interface (they may be prefixed with `k8s-sandbox.` depending on the MCP configuration):

- **`run_command`**
  - **Arguments:** `sandbox_claim` (string), `command` (string - shell command or python inline script), `timeout` (int - seconds before the command timeout).
  - **Returns:** JSON object containing `stdout`, `stderr`, and `exit_code`, or JSON with `error` field.
  - **Purpose:** Executes commands inside the provisioned sandbox.

- **`terminate_sandbox`**
  - **Arguments:** `sandbox_claim` (string).
  - **Returns:** Success or error JSON object. Success example: {"message": f"Sandbox sandbox-asdfds successfully terminated.", "status": "success"}. Failure example: return {"error": f"Error terminating sandbox: couldn't find such sandbox", "status": "failed"}
  - **Purpose:** Destroys the Kubernetes Pod and frees resources.- **`run_command`**
  - **Arguments:** `sandbox_claim` (string), `command` (string - shell command or python inline script), `timeout` (int - seconds before the command timeout).
  - **Returns:** JSON object containing `stdout`, `stderr`, and `exit_code`, or JSON with `error` field.
  - **Purpose:** Executes commands inside the provisioned sandbox.

- **`terminate_sandbox`**
  - **Arguments:** `sandbox_claim` (string).
  - **Returns:** Success or error JSON object. Success example: {"message": f"Sandbox sandbox-asdfds successfully terminated.", "status": "success"}. Failure example: return {"error": f"Error terminating sandbox: couldn't find such sandbox", "status": "failed"}
  - **Purpose:** Destroys the Kubernetes Pod and frees resources.

## Strict Usage Workflow

ALWAYS follow this exact sequence when using the sandbox:

1. **Initialize:** Call `create_sandbox` and store the returned `sandbox_claim` in your context.
2. **Execute:** Call `run_command` using the `sandbox_claim` as many times as needed to complete the task.
3. **Cleanup:** Call `terminate_sandbox` when the task is complete, even if previous steps failed. Do not leave orphaned sandboxes running in the cluster.

### Example Workflow Concept
*(Do not write Python wrappers for this, use the provided MCP tools directly)*
1. Tool Call: `create_sandbox(warmpool="simple-sandbox-warmpool")` -> returns `{"sandbox_claim": "sbx-12345","status": "success"}`
2. Tool Call: `run_command(sandbox_claim="sbx-12345", command="pip install requests")`
3. Tool Call: `run_command(sandbox_claim="sbx-12345", command="python -c 'import requests; print(requests.get(\"https://example.com\").status_code)'")`
4. Tool Call: `terminate_sandbox(sandbox_claim="sbx-12345")`

## Troubleshooting

- **Tools not found:** If the MCP tools are not available in your prompt, the MCP server might not be running. Check the MCP registration using the `exec` tool: `openclaw mcp list`.
- **Missing packages:** If it fails to start the server, verify that `mcp` and `k8s-agent-sandbox` Python packages are installed: `python3 -m pip show mcp k8s-agent-sandbox`.
