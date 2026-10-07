def fraud_agent(state):

    signals = []

    financial = state.get(
        "financial_data",
        {}
    )

    bank = state.get(
        "bank_analysis",
        {}
    )

    application_revenue = financial.get(
        "revenue"
    )

    bank_inflow = bank.get(
        "monthly_inflow"
    )

    if (
        application_revenue
        and bank_inflow
    ):

        annualized_inflow = (
            bank_inflow * 12
        )

        if annualized_inflow < (
            application_revenue * 0.5
        ):

            signals.append({
                "type": "REVENUE_MISMATCH",
                "severity": "HIGH"
            })

    emi_bounces = bank.get(
        "emi_bounces",
        0
    )

    if emi_bounces > 0:

        signals.append({
            "type": "EMI_BOUNCES",
            "severity": "MEDIUM",
            "count": emi_bounces
        })

    if signals:

        status = "REVIEW"
        score = 0.7

    else:

        status = "CLEAR"
        score = 0.1

    return {
        "fraud_signals": signals,
        "fraud_score": score,
        "fraud_status": status,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["fraud_agent"]
        )
    }