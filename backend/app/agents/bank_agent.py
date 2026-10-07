from ..tools.bankstatement_tool import fetch_bank_transactions


def bank_agent(state):

    customer = state["customer"]

    account_id = customer.get(
        "bank_account_id"
    )

    if not account_id:

        return {
            "bank_analysis": {
                "status": "NOT_AVAILABLE"
            },
            "completed_agents": (
                state.get("completed_agents", [])
                + ["bank_agent"]
            )
        }

    result = fetch_bank_transactions.invoke({
        "account_id": account_id,
        "start_date": "2025-01-01",
        "end_date": "2025-12-31"
    })

    analysis = {

        "average_balance":
            result.get("average_balance"),

        "monthly_inflow":
            result.get("monthly_inflow"),

        "monthly_outflow":
            result.get("monthly_outflow"),

        "emi_bounces":
            result.get("emi_bounces"),

        "cash_flow_stability":
            "MEDIUM"
    }

    return {
        "bank_analysis": analysis,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["bank_agent"]
        )
    }