def evaluate_policy(
    credit_score,
    dscr,
    debt_equity
):

    results = []

    # Credit score
    results.append({
        "rule_id": "MIN_CREDIT_SCORE",
        "required": 700,
        "actual": credit_score,
        "result":
            "PASS"
            if credit_score >= 700
            else "FAIL"
    })

    # DSCR
    results.append({
        "rule_id": "MIN_DSCR",
        "required": 1.30,
        "actual": dscr,
        "result":
            "PASS"
            if dscr is not None
            and dscr >= 1.30
            else "FAIL"
    })

    # Debt / Equity
    results.append({
        "rule_id": "MAX_DEBT_EQUITY",
        "required": 2.0,
        "actual": debt_equity,
        "result":
            "PASS"
            if debt_equity is not None
            and debt_equity <= 2.0
            else "FAIL"
    })

    return results


def policy_engine(state):

    credit_score = state[
        "credit_analysis"
    ].get("credit_score")

    metrics = state[
        "financial_metrics"
    ]

    results = evaluate_policy(
        credit_score=credit_score,
        dscr=metrics.get("dscr"),
        debt_equity=metrics.get(
            "debt_equity"
        )
    )

    exceptions = [
        result
        for result in results
        if result["result"] == "FAIL"
    ]

    return {
        "policy_results": results,
        "policy_exceptions": exceptions,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["policy_engine"]
        )
    }