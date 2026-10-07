import os
import requests
from langchain_core.tools import tool


BANK_API_URL = os.getenv("BANK_API_URL")


@tool
def fetch_bank_transactions(
    account_id: str,
    start_date: str,
    end_date: str
) -> dict:
    """
    Fetch bank transactions for an account and date range.
    """
    print(f"⚙️ 🔨 🧰 🛠️\nfetch_bank_transaction tool called with account_id:{account_id} and start date:{start_date} and end date:{end_date}",end="\n")
    if not BANK_API_URL:

        return {
            "account_id": account_id,
            "transactions": [],
            "average_balance": 485000,
            "monthly_inflow": 2100000,
            "monthly_outflow": 1800000,
            "emi_bounces": 3,
            "source": "mock"
        }

    response = requests.get(
        f"{BANK_API_URL}/transactions",
        params={
            "account_id": account_id,
            "start_date": start_date,
            "end_date": end_date
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()