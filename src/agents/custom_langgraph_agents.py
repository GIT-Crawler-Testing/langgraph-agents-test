
"""LangGraph network security incident pipeline.

Demonstrates LangGraph agents with associated tools and models, agents with models only,
orphan standalone tools, and an orphan MCP server configuration.
"""

from typing import Annotated, TypedDict

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages


# ---------------------------------------------------------------------------
# Models (Multiple Models)
# ---------------------------------------------------------------------------

llm_gpt45_preview = ChatOpenAI(model="gpt-4.5-preview", temperature=0.2)
llm_o3_mini = ChatOpenAI(model="o3-mini", temperature=1.0)


# ---------------------------------------------------------------------------
# Tools (2 Associated, 2 Orphan)
# ---------------------------------------------------------------------------

@tool("DNS Zone Transfer Checker")
def dns_zone_transfer_checker(domain: str) -> str:
    """Tests authoritative DNS nameservers for insecure AXFR zone transfer vulnerabilities."""
    return f"Zone transfer check for {domain}: AXFR refused across all nameservers (Secure)"


@tool("BGP Route Leak Detector")
def bgp_route_leak_detector(asn: int, prefix: str) -> str:
    """Analyzes BGP routing tables and detects unauthorized route leaks and hijacking events."""
    return f"BGP route analysis for AS{asn} prefix {prefix}: No route leaks or hijacks detected"


@tool("TLS Cipher Suite Auditor")
def tls_cipher_suite_auditor(host: str, port: int = 443) -> str:
    """Audits TLS protocol versions and cipher suites for weak or deprecated algorithms."""
    return f"TLS audit for {host}:{port}: TLS 1.3 enforced, forward secrecy enabled (Grade A+)"


@tool("SNMP Trap Event Correlator")
def snmp_trap_event_correlator(device_ip: str, trap_oid: str) -> str:
    """Correlates SNMP trap notifications from network switches with incident alarm streams."""
    return f"SNMP correlation on {device_ip} for OID {trap_oid}: Matched baseline event profile"


# ---------------------------------------------------------------------------
# MCP Server (Orphan - not associated with any agent or graph node)
# ---------------------------------------------------------------------------

mcp_network_telemetry_server = {
    "server_name": "mcp-network-telemetry-server",
    "transport": "stdio",
    "command": "uvx",
    "args": ["mcp-server-network-telemetry", "--port", "9090"],
    "env": {"TELEMETRY_SAMPLE_RATE": "100ms", "SECURE_TRANSPORT": "true"},
}


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------

class NetworkSecurityState(TypedDict):
    messages: Annotated[list, add_messages]
    incident_context: dict


# ---------------------------------------------------------------------------
# Agents (Graph Nodes)
# - 2 agents associated with tools & models
# - 2 agents associated with a model only
# ---------------------------------------------------------------------------

def packet_inspection_agent(state: NetworkSecurityState) -> NetworkSecurityState:
    """Agent 1: Associated with model 'llm_gpt45_preview' and tool 'dns_zone_transfer_checker'."""
    model_with_tool = llm_gpt45_preview.bind_tools([dns_zone_transfer_checker])
    response = model_with_tool.invoke(state["messages"])
    return {"messages": [response], "incident_context": state.get("incident_context", {})}


def perimeter_anomaly_agent(state: NetworkSecurityState) -> NetworkSecurityState:
    """Agent 2: Associated with model 'llm_o3_mini' and tool 'bgp_route_leak_detector'."""
    model_with_tool = llm_o3_mini.bind_tools([bgp_route_leak_detector])
    response = model_with_tool.invoke(state["messages"])
    return {"messages": [response], "incident_context": state.get("incident_context", {})}


def threat_correlation_agent(state: NetworkSecurityState) -> NetworkSecurityState:
    """Agent 3: Associated with model 'llm_gpt45_preview' only (no tools)."""
    response = llm_gpt45_preview.invoke(state["messages"])
    return {"messages": [response], "incident_context": state.get("incident_context", {})}


def mitigation_enforcement_agent(state: NetworkSecurityState) -> NetworkSecurityState:
    """Agent 4: Associated with model 'llm_o3_mini' only (no tools)."""
    response = llm_o3_mini.invoke(state["messages"])
    return {"messages": [response], "incident_context": state.get("incident_context", {})}


# ---------------------------------------------------------------------------
# Graph: Nodes
# ---------------------------------------------------------------------------

graph = StateGraph(NetworkSecurityState)

graph.add_node("Packet Inspection Agent", packet_inspection_agent)
graph.add_node("Perimeter Anomaly Agent", perimeter_anomaly_agent)
graph.add_node("Threat Correlation Agent", threat_correlation_agent)
graph.add_node("Mitigation Enforcement Agent", mitigation_enforcement_agent)


# ---------------------------------------------------------------------------
# Graph: Edges
# ---------------------------------------------------------------------------

graph.set_entry_point("Packet Inspection Agent")
graph.add_edge("Packet Inspection Agent", "Perimeter Anomaly Agent")
graph.add_edge("Perimeter Anomaly Agent", "Threat Correlation Agent")
graph.add_edge("Threat Correlation Agent", "Mitigation Enforcement Agent")
graph.add_edge("Mitigation Enforcement Agent", END)

pipeline = graph.compile()


if __name__ == "__main__":
    print(pipeline.get_graph().draw_ascii())
