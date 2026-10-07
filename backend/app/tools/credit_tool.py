import os
import requests
from langchain_core.tools import tool


CREDIT_API_URL = os.getenv("CREDIT_API_URL")


@tool
def fetch_credit_report(
    customer_id: str
) -> dict:
    """
    Fetch a customer's credit report from the configured credit bureau API.
    """
    print(f"⚙️ 🔨 🧰 🛠️\nfetch_credit_report tool called with customer_id :{customer_id}",end="\n")
    if not CREDIT_API_URL:

        return {
            "customer_id": customer_id,
            "credit_score": 768,
            "active_accounts": 4,
            "closed_accounts": 7,
            "delinquencies": 0,
            "recent_inquiries": 2,
            "credit_utilization": 0.34,
            "payment_history": "GOOD",
            "source": "mock"
        }

    response = requests.get(
        f"{CREDIT_API_URL}/customers/{customer_id}/credit-report",
        timeout=30
    )

    response.raise_for_status()

    return response.json()