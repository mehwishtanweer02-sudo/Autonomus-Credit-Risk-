from app.models.models import models
llm = models(model_name="stealth/space-bunny-alpha", temperature=0,provider="openrouter")


EXPLANATION_PROMPT = """
Create a concise underwriting report.

Application:
{application}

Financial Analysis:
{financial}

Credit:
{credit}

Policy:
{policy}

Risk:
{risk}

Fraud:
{fraud}

Underwriting:
{underwriting}

Recommendation:
{recommendation}

Structure:

# Executive Summary

# Customer Assessment

# Financial Assessment

# Credit Assessment

# Policy Assessment

# Risk Assessment

# Fraud / Anomaly Assessment

# Key Strengths

# Key Concerns

# Recommendation

Do not add information that is not present.
"""


def explanation_agent(state):

    response = llm.invoke(
        EXPLANATION_PROMPT.format(
            application=state.get(
                "application_id"
            ),
            financial=state.get(
                "financial_metrics"
            ),
            credit=state.get(
                "credit_analysis"
            ),
            policy=state.get(
                "policy_results"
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
            },
            underwriting=state.get(
                "underwriting_analysis"
            ),
            recommendation=state.get(
                "recommendation"
            )
        )
    )

    return {
        "final_report": response.content,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["explanation_agent"]
        ),
        "workflow_status": "COMPLETED"
    }