from app.models.models import models

llm = models(model_name="stealth/space-bunny-alpha", temperature=0,provider="openrouter")

UNDERWRITING_PROMPT = """
You are an underwriting analysis assistant.

Analyze the following structured information.

Customer:
{customer}

Loan:
{loan}

Document:
{document_analysis}

Financial Metrics:
{financial}

Credit:
{credit}

Bank:
{bank}

Policy Results:
{policy}

Risk:
{risk}

Fraud:
{fraud}

Provide:

1. Executive assessment
2. Strengths
3. Concerns
4. Policy exceptions
5. Required additional information
6. Recommended action

Possible actions:

APPROVE
REFER
REQUEST_INFORMATION
DECLINE

Do not invent facts.

Every material claim should be supported
by the supplied information.
"""


def underwriting_agent(state):
    # print("Agent completed" , state.get("completed_agents",[]))
    response = llm.invoke(
        UNDERWRITING_PROMPT.format(
            customer=state.get(
                "customer",
                {}
            ),
            document_analysis=state.get("document_analysis",{}),
            loan=state.get(
                "loan_details",
                {}
            ),
            financial=state.get(
                "financial_metrics",
                {}
            ),
            credit=state.get(
                "credit_analysis",
                {}
            ),
            bank=state.get(
                "bank_analysis",
                {}
            ),
            policy=state.get(
                "policy_results",
                []
            ),
            risk={
                "score": state.get(
                    "risk_score"
                ),
                "level": state.get(
                    "risk_level"
                ),
                "factors": state.get(
                    "risk_factors"
                )
            },
            fraud={
                "status": state.get(
                    "fraud_status"
                ),
                "signals": state.get(
                    "fraud_signals"
                )
            }
        )
    )
    # print("Agent done ")
    return {
        "underwriting_analysis": {
            "analysis": response.content
        },
        "completed_agents": (
            state.get("completed_agents", [])
            + ["underwriting_agent"]
        )
    }