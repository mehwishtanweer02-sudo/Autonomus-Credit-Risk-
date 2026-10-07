import os
import requests
from langchain_core.tools import tool


GST_API_URL = os.getenv("GST_API_URL")


@tool
def verify_gst(
    gst_number: str
) -> dict:
    """
    Verify a GST registration number.
    """
    print(f"⚙️ 🔨 🧰 🛠️\nGST tool called with gst number:{gst_number}",end="\n")
    if not GST_API_URL:
        return {
            "gst_number": gst_number,
            "valid": True,
            "business_name": "Mock Business",
            "status": "ACTIVE",
            "source": "mock"
        }

    response = requests.get(
        f"{GST_API_URL}/verify/{gst_number}",
        timeout=20
    )

    response.raise_for_status()

    return response.json()