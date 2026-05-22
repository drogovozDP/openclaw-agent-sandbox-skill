from mcp.server.fastmcp import FastMCP
from k8s_agent_sandbox import SandboxClient
from k8s_agent_sandbox.models import SandboxLocalTunnelConnectionConfig

mcp = FastMCP("k8s_sandbox")

client = SandboxClient(connection_config=SandboxLocalTunnelConnectionConfig())

active_sandboxes = {}

@mcp.tool()
def create_sandbox(template: str = "python-sandbox-template", namespace: str = "default") -> str:
    """Создает новую изолированную песочницу в Kubernetes. Возвращает sandbox_id."""
    try:
        sandbox = client.create_sandbox(template=template, namespace=namespace)
        active_sandboxes[sandbox.sandbox_id] = sandbox
        return sandbox.sandbox_id
    except Exception as e:
        return f"Error creating sandbox: {str(e)}"

@mcp.tool()
def run_command(sandbox_id: str, command: str) -> dict:
    """Выполняет shell/python команду в указанной песочнице."""
    if sandbox_id not in active_sandboxes:
        return {"error": f"Sandbox {sandbox_id} not found or expired."}

    sandbox = active_sandboxes[sandbox_id]
    try:
        result = sandbox.commands.run(command)
        return {
            "stdout": result.stdout,
            "stderr": result.stderr,
            "exit_code": result.exit_code
        }
    except Exception as e:
        return {"error": str(e)}

@mcp.tool()
def terminate_sandbox(sandbox_id: str) -> str:
    """Останавливает и удаляет песочницу. ВСЕГДА вызывайте после завершения работы."""
    if sandbox_id in active_sandboxes:
        try:
            active_sandboxes[sandbox_id].terminate()
            del active_sandboxes[sandbox_id]
            return f"Sandbox {sandbox_id} successfully terminated."
        except Exception as e:
            return f"Error terminating sandbox: {str(e)}"
    return "Sandbox not found."

if __name__ == "__main__":
    mcp.run()
