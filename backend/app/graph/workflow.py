from langgraph.graph import (
    StateGraph,
    START,
    END
)

from ..graph.states import UnderwritingState

from ..agents.customer_agent import customer_agent
from ..agents.document_agent import document_agent
from ..agents.extraction_agent import extraction_agent
from ..agents.financial_agent import financial_agent
from ..agents.bank_agent import bank_agent
from ..agents.credit_agent import credit_agent
from ..agents.policy_agent import policy_agent
from ..agents.policy_engine import policy_engine
from ..agents.fraud_agent import fraud_agent
from ..agents.risk_agent import risk_agent
from ..agents.underwriting_agent import underwriting_agent
from ..agents.decision_engine import decision_engine
from ..agents.explanation_agent import explanation_agent


def build_graph():
    print("Building graph started ")
    graph = StateGraph(
        UnderwritingState
    )

    graph.add_node(
        "customer_agent",
        customer_agent
    )

    graph.add_node(
        "document_agent",
        document_agent
    )

    graph.add_node(
        "extraction_agent",
        extraction_agent
    )

    graph.add_node(
        "financial_agent",
        financial_agent
    )

    graph.add_node(
        "bank_agent",
        bank_agent
    )

    graph.add_node(
        "credit_agent",
        credit_agent
    )

    graph.add_node(
        "policy_agent",
        policy_agent
    )

    graph.add_node(
        "policy_engine",
        policy_engine
    )

    graph.add_node(
        "fraud_agent",
        fraud_agent
    )

    graph.add_node(
        "risk_agent",
        risk_agent
    )

    graph.add_node(
        "underwriting_agent",
        underwriting_agent
    )

    graph.add_node(
        "decision_engine",
        decision_engine
    )

    graph.add_node(
        "explanation_agent",
        explanation_agent
    )

    # Workflow
    graph.add_edge(
        START,
        "customer_agent"
    )

    graph.add_edge(
        "customer_agent",
        "document_agent"
    )

    graph.add_edge(
        "document_agent",
        "extraction_agent"
    )

    graph.add_edge(
        "extraction_agent",
        "financial_agent"
    )

    graph.add_edge(
        "financial_agent",
        "bank_agent"
    )

    graph.add_edge(
        "bank_agent",
        "credit_agent"
    )

    graph.add_edge(
        "credit_agent",
        "policy_agent"
    )

    graph.add_edge(
        "policy_agent",
        "policy_engine"
    )

    graph.add_edge(
        "policy_engine",
        "fraud_agent"
    )

    graph.add_edge(
        "fraud_agent",
        "risk_agent"
    )

    graph.add_edge(
        "risk_agent",
        "underwriting_agent"
    )

    graph.add_edge(
        "underwriting_agent",
        "decision_engine"
    )

    graph.add_edge(
        "decision_engine",
        "explanation_agent"
    )

    graph.add_edge(
        "explanation_agent",
        END
    )
    print("Building graph ended ")
    return graph.compile()