def safe_divide(a, b):

    if b in (None, 0):
        return None

    return a / b


def calculate_financial_metrics(
    data: dict
):

    revenue = data.get("revenue", 0)
    ebitda = data.get("ebitda", 0)
    debt = data.get("total_debt", 0)
    equity = data.get("net_worth", 0)
    assets = data.get("total_assets", 0)
    liabilities = data.get(
        "total_liabilities",
        0
    )
    net_income = data.get(
        "net_income",
        0
    )

    return {

        "debt_equity": safe_divide(
            debt,
            equity
        ),

        "current_ratio": safe_divide(
            assets,
            liabilities
        ),

        "ebitda_margin": safe_divide(
            ebitda,
            revenue
        ),

        "net_profit_margin": safe_divide(
            net_income,
            revenue
        )
    }


def financial_agent(state):

    extracted = state.get(
        "extracted_data",
        {}
    )

    # In production normalize extraction
    # into a validated FinancialData schema.
    financial_data = state.get(
        "financial_data",
        {}
    )

    metrics = calculate_financial_metrics(
        financial_data
    )

    return {
        "financial_metrics": metrics,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["financial_agent"]
        )
    }