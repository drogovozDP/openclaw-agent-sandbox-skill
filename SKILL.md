# Kubernetes Agent Sandbox Manager (MCP)

Use this skill when a task requires running code, executing untrusted scripts, or performing heavy parallel workloads in an isolated Kubernetes environment.

This skill relies on a local MCP server that manages the `k8s-agent-sandbox` SDK under the hood.

## Architecture & State
Unlike basic shell execution, this sandbox is **stateful**. 
When you create a sandbox, a persistent Kubernetes Pod is provisioned. You can run multiple sequential commands in the same sandbox (e.g., install a package, then run a script). 

## Available MCP Tools

Once the MCP server is registered, you should have access to the following tools directly in your tool-calling interface (they may be prefixed with `k8s-sandbox.` depending on the MCP configuration):

- **`create_sandbox`**
  - **Arguments:** `template` (e.g., "python-sandbox-template"), `namespace` (default: "default").
  - **Returns:** A unique `sandbox_id`.
  - **Purpose:** Provisions the isolated environment.

- **`run_command`**
  - **Arguments:** `sandbox_id` (string), `command` (string - shell command or python inline script).
  - **Returns:** JSON object containing `stdout`, `stderr`, and `exit_code`.
  - **Purpose:** Executes commands inside the provisioned sandbox.

- **`terminate_sandbox`**
  - **Arguments:** `sandbox_id` (string).
  - **Returns:** Success or error message.
  - **Purpose:** Destroys the Kubernetes Pod and frees resources.

## Strict Usage Workflow

ALWAYS follow this exact sequence when using the sandbox:

1. **Initialize:** Call `create_sandbox` and store the returned `sandbox_id` in your context.
2. **Execute:** Call `run_command` using the `sandbox_id` as many times as needed to complete the task.
3. **CLEANUP (CRITICAL):** You **MUST** call `terminate_sandbox` when the task is complete, even if previous steps failed. Do not leave orphaned sandboxes running in the cluster.

### Example Workflow Concept
*(Do not write Python wrappers for this, use the provided MCP tools directly)*
1. Tool Call: `create_sandbox(template="python-sandbox-template")` -> returns `"sbx-12345"`
2. Tool Call: `run_command(sandbox_id="sbx-12345", command="pip install requests")`
3. Tool Call: `run_command(sandbox_id="sbx-12345", command="python -c 'import requests; print(requests.get(\"https://example.com\").status_code)'")`
4. Tool Call: `terminate_sandbox(sandbox_id="sbx-12345")`

## Troubleshooting

- **Tools not found:** If the MCP tools are not available in your prompt, the MCP server might not be running. Check the MCP registration using the `exec` tool: `mcporter list k8s-sandbox`.
- **Missing packages:** If `mcporter` fails to start the server, verify that `mcp` and `k8s-agent-sandbox` Python packages are installed on the host environment: `python3 -m pip show mcp k8s-agent-sandbox`.
