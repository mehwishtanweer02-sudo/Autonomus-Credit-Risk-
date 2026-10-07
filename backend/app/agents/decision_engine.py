def decision_engine(state):

    # Fraud requires review
    if state.get(
        "fraud_status"
    ) == "REVIEW":

        return {
            "recommendation": {
                "decision": "REFER",
                "reason": "Fraud/anomaly signals detected"
            },
            "human_review_required": True,
            "human_review_reason": [
                "Fraud/anomaly signals detected"
            ]
        }

    # Policy exceptions
    if state.get(
        "policy_exceptions"
    ):

        return {
            "recommendation": {
                "decision": "REFER",
                "reason": "Policy exception detected"
            },
            "human_review_required": True,
            "human_review_reason": [
                "Policy exception detected"
            ]
        }

    # Missing documents
    if state.get(
        "missing_documents"
    ):

        return {
            "recommendation": {
                "decision": "REQUEST_INFORMATION"
            }
        }

    # Risk
    risk_level = state.get(
        "risk_level"
    )

    if risk_level == "HIGH":

        return {
            "recommendation": {
                "decision": "REFER",
                "reason": "High risk classification"
            },
            "human_review_required": True,
            "human_review_reason": [
                "High risk classification"
            ]
        }

    return {
        "recommendation": {
            "decision": "APPROVE"
        },
        "human_review_required": False
    }