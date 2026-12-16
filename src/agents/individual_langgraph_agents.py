"""Standalone individual LangGraph agents inventory.

Defines each agent as its own independent compiled LangGraph agent object,
allowing static scanners to discover and inventory each agent individually.
Includes associated models and tools, orphan standalone tools, and an orphan MCP server.
"""

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent


# ---------------------------------------------------------------------------
# Models (Multiple Foundation Models)
# ---------------------------------------------------------------------------

llm_o1_preview = ChatOpenAI(model="o1-preview", temperature=1.0)
llm_claude_35_sonnet = ChatOpenAI(model="claude-3-5-sonnet", temperature=0.2)


# ---------------------------------------------------------------------------
# Tools (2 Associated, 2 Orphan)
# ---------------------------------------------------------------------------

@tool("RADIUS Authentication Traffic Analyzer")
def radius_auth_traffic_analyzer(auth_packet_hex: str) -> str:
    """Analyzes RADIUS authentication and accounting packets for credential stuffing attacks."""
    return f"RADIUS packet {auth_packet_hex[:12]}... parsed: Access-Request accepted, no anomalies"


@tool("IPSec Tunnel Rekey Auditor")
def ipsec_tunnel_rekey_auditor(spi_id: str, lifetime_seconds: int) -> str:
    """Monitors Phase 2 Security Association (SA) rekey intervals across IPSec VPN tunnels."""
    return f"IPSec SA {spi_id} rekey audit: Valid lifetime ({lifetime_seconds}s), PFS group 14 active"


@tool("NetFlow Sampling Rate Verifier")
def netflow_sampling_rate_verifier(router_id: str, interface: str) -> str:
    """Verifies flow export sampling rates and detects packet drop counters in NetFlow v9/IPFIX."""
    return f"NetFlow exporter {router_id}:{interface} verified: 1:1000 sampling rate, 0 dropped flows"


@tool("VXLAN VNI Segmentation Checker")
def vxlan_vni_segmentation_checker(vni_id: int, vtep_ip: str) -> str:
    """Validates VXLAN overlay isolation and multi-tenant VNI mappings across VTEP endpoints."""
    return f"VXLAN VNI {vni_id} on VTEP {vtep_ip}: Overlay isolation intact, no leaky tenant routes"


# ---------------------------------------------------------------------------
# MCP Server (Orphan - standalone configuration, not attached to any agent)
# ---------------------------------------------------------------------------

mcp_telemetry_collection_server = {
    "server_name": "mcp-telemetry-collection-server",
    "transport": "stdio",
    "command": "uvx",
    "args": ["mcp-server-telemetry-collection", "--port", "9191"],
    "env": {"INGESTION_RATE_LIMIT": "5000/s", "METRICS_AUTH": "enabled"},
}


# ---------------------------------------------------------------------------
# Individual Standalone Agents (4 Distinct Compiled LangGraph Agents)
# - 2 agents associated with tools & models
# - 2 agents associated with a model only
# ---------------------------------------------------------------------------

# Agent 1: Associated with model 'llm_o1_preview' and tool 'radius_auth_traffic_analyzer'
radius_auth_agent = create_react_agent(
    model=llm_o1_preview,
    tools=[radius_auth_traffic_analyzer],
    name="radius_auth_agent",
)

# Agent 2: Associated with model 'llm_claude_35_sonnet' and tool 'ipsec_tunnel_rekey_auditor'
ipsec_rekey_agent = create_react_agent(
    model=llm_claude_35_sonnet,
    tools=[ipsec_tunnel_rekey_auditor],
    name="ipsec_rekey_agent",
)

# Agent 3: Associated with model 'llm_o1_preview' only (no tools)
flow_forensics_agent = create_react_agent(
    model=llm_o1_preview,
    tools=[],
    name="flow_forensics_agent",
)

# Agent 4: Associated with model 'llm_claude_35_sonnet' only (no tools)
quarantine_enforcer_agent = create_react_agent(
    model=llm_claude_35_sonnet,
    tools=[],
    name="quarantine_enforcer_agent",
)


# ---------------------------------------------------------------------------
# Agent Registry List
# ---------------------------------------------------------------------------

all_langgraph_agents = [
    radius_auth_agent,
    ipsec_rekey_agent,
    flow_forensics_agent,
    quarantine_enforcer_agent,
]


if __name__ == "__main__":
    print(f"Loaded {len(all_langgraph_agents)} individual LangGraph agents:")
    for agent in all_langgraph_agents:
        print(f" - {agent.name}")
