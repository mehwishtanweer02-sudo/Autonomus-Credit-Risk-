def risk_agent(state):

    credit = state[
        "credit_analysis"
    ]

    financial = state[
        "financial_metrics"
    ]

    bank = state[
        "bank_analysis"
    ]

    policy_exceptions = state.get(
        "policy_exceptions",
        []
    )

    fraud_signals = state.get(
        "fraud_signals",
        []
    )

    score = 50

    risk_factors = []

    # Credit
    credit_score = credit.get(
        "credit_score"
    )

    if credit_score:

        if credit_score >= 750:
            score += 15

        elif credit_score < 650:
            score -= 15
            risk_factors.append({
                "factor": "LOW_CREDIT_SCORE",
                "impact": "NEGATIVE"
            })

    # Leverage
    debt_equity = financial.get(
        "debt_equity"
    )

    if debt_equity is not None:

        if debt_equity <= 1:
            score += 10

        elif debt_equity > 2:
            score -= 15

            risk_factors.append({
                "factor": "HIGH_LEVERAGE",
                "impact": "NEGATIVE"
            })

    # Policy
    if policy_exceptions:

        score -= 15

        risk_factors.append({
            "factor": "POLICY_EXCEPTION",
            "impact": "NEGATIVE"
        })

    # Fraud
    if fraud_signals:

        score -= 20

        risk_factors.append({
            "factor": "FRAUD_SIGNAL",
            "impact": "NEGATIVE"
        })

    score = max(
        0,
        min(100, score)
    )

    if score >= 75:
        risk_level = "LOW"

    elif score >= 50:
        risk_level = "MEDIUM"

    else:
        risk_level = "HIGH"

    return {
        "risk_score": score,
        "risk_level": risk_level,
        "risk_factors": risk_factors,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["risk_agent"]
        )
    }