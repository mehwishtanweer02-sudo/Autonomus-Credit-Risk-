from ..tools.credit_tool import fetch_credit_report


def credit_agent(state):

    customer_id = state[
        "customer"
    ]["customer_id"]

    report = fetch_credit_report.invoke({
        "customer_id": customer_id
    })

    analysis = {

        "credit_score":
            report.get("credit_score"),

        "active_accounts":
            report.get("active_accounts"),

        "delinquencies":
            report.get("delinquencies"),

        "credit_utilization":
            report.get("credit_utilization"),

        "payment_history":
            report.get("payment_history")
    }

    return {
        "credit_report": report,
        "credit_analysis": analysis,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["credit_agent"]
        )
    }