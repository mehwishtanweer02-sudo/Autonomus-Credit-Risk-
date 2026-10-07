from ..tools.kyc_tool import verify_identity
from ..tools.gst_tool import verify_gst
from langgraph.types import Command
from langgraph.graph import (
    END
)
import json
from langgraph.config import get_stream_writer


with open("app/data/dummy_data.json", "r", encoding="utf-8") as file:
    states = json.load(file)


#hellpppppoooooooooooooooogit

def customer_agent(state):
    """
    Customer Agent

    1. Loads customer/application details.
    2. Verifies customer identity using the bank customer master.
    3. Verifies GST if applicable.
    4. Stores the verification result in the workflow state.
    """

    # ---------------------------------------------------------
    # Load application/customer details
    # ---------------------------------------------------------
    
    
    
    if state["application_id"] not in states:
        return Command(
        update={
            "errors": state.get("errors", []) + [
                {state["application_id"]: "No Details found"}
            ]
        },
        goto=END,
    )
    application = states[state["application_id"]]

    customer = application["customer"]
    loan_details = application["loan_details"]
    required_documents = application["required_documents"]
    documents = application["documents"]


    

    evidence = []

    # ---------------------------------------------------------
    # Identity Verification
    # ---------------------------------------------------------

    identity_result = verify_identity.invoke({
        "name": customer.get("full_name", ""),
        "pan": customer.get("pan", ""),
        "aadhaar": customer.get("aadhaar", ""),
        "date_of_birth": customer.get("date_of_birth", "")
    })


    # ---------------------------------------------------------
    # GST Verification
    # ---------------------------------------------------------

    gst_result = None

    if customer.get("gst_number"):
        gst_result = verify_gst.invoke({
            "gst_number": customer["gst_number"]
        })

    # ---------------------------------------------------------
    # Overall Customer Verification
    # ---------------------------------------------------------

    identity_verified = identity_result.get(
        "verified",
        False
    )

    gst_verified = (
        gst_result is None
        or gst_result.get("valid", False)
    )

    verified = (
        identity_verified
        and gst_verified
    )

    result = {
        "status": "VERIFIED" if verified else "FAILED",

        "identity": identity_result,

        "gst": gst_result
    }

    # ---------------------------------------------------------
    # Evidence
    # ---------------------------------------------------------

    evidence.append({
        "type": "KYC",
        "source": identity_result.get(
            "source",
            "BANK_CUSTOMER_MASTER"
        ),
        "result": identity_result
    })

    # ---------------------------------------------------------
    # Return updated workflow state
    # ---------------------------------------------------------

    return {
    "application_id": state["application_id"],
    "customer": customer,
    "loan_details": loan_details,
    "required_documents": required_documents,
    "documents": documents,
    "customer_verification": result,
    "evidence": (
        state.get("evidence", [])
        + evidence
    ),
    "completed_agents": (
        state.get("completed_agents", [])
        + ["customer_agent"]
    ),
    "errors": state.get("errors", [])
}