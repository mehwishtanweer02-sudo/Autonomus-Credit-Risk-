from ..tools.policy_tool import retrieve_policy


def policy_agent(state):

    loan = state[
        "loan_details"
    ]

    query = f"""
    Determine the underwriting policies
    applicable to:

    Loan type:
    {loan.get("loan_type")}

    Loan amount:
    {loan.get("requested_amount")}

    Tenure:
    {loan.get("tenure_months")} months
    """

    policies = retrieve_policy.invoke({
        "query": query,
        "top_k": 8
    })

    return {
        "applicable_policies": policies,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["policy_agent"]
        )
    }