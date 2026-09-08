"""Probe: Temporal namespaces via live gRPC."""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

async def main():
    from temporalio.client import Client
    from temporalio.api.workflowservice.v1 import ListNamespacesRequest
    client = await Client.connect(os.getenv("TEMPORAL_ADDRESS", "localhost:7233"))
    resp = await client.workflow_service.list_namespaces(ListNamespacesRequest())
    print("TEMPORAL_LIVE_OK namespaces=", [n.namespace_info.name for n in resp.namespaces])

if __name__ == "__main__":
    asyncio.run(main())
