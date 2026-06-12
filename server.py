from mcp.server.fastmcp import FastMCP
from k8s_agent_sandbox import AsyncSandboxClient
from k8s_agent_sandbox.models import SandboxDirectConnectionConfig

mcp = FastMCP("k8s_sandbox")

client = AsyncSandboxClient(
    connection_config=SandboxDirectConnectionConfig(
        api_url="http://sandbox-router-svc.default.svc.cluster.local:8080",
        server_port=8888
    )
)

@mcp.tool()
async def create_sandbox(warmpool: str="simple-sandbox-warmpool", namespace: str="default", shutdown_after_seconds: int=600) -> dict:
    try:
        sandbox = await client.create_sandbox(warmpool=warmpool, namespace=namespace, shutdown_after_seconds=shutdown_after_seconds)
        return {"sandbox_claim": sandbox.claim_name, "status": "success"}
    except Exception as e:
        return {"error": f"Failed to create sandbox: {str(e)}", "status": "failed"}

@mcp.tool()
async def run_command(sandbox_claim: str, command: str, timeout: int=60) -> dict:
    try:
        sandbox = await client.get_sandbox(sandbox_claim)
        result = await sandbox.commands.run(command, timeout=timeout)
        return {"stdout": result.stdout, "stderr": result.stderr, "exit_code": result.exit_code}
    except Exception as e:
        return {"error": f"Failed to run command: {str(e)}"}

@mcp.tool()
async def terminate_sandbox(sandbox_claim: str) -> dict:
    try:
        sandbox = await client.get_sandbox(sandbox_claim)
        await sandbox.terminate()
        return {"message": f"Sandbox {sandbox_claim} successfully terminated.", "status": "success"}
    except Exception as e:
        return {"error": f"Error terminating sandbox: {str(e)}", "status": "failed"}

if __name__ == "__main__":
    mcp.run()
