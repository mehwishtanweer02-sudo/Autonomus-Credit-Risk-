from langchain_core.tools import tool

from .customer_verification_tool import verify_customer_identity


@tool
def verify_identity(
    name: str,
    pan: str,
    aadhaar: str,
    date_of_birth: str
) -> dict:
    """
    Verify customer identity against the bank's
    customer master data.

    The customer master is currently a CSV/Excel file
    for the POC. Later this can be replaced with an
    authorized KYC/API integration.
    """

    print(
        f"⚙️ KYC tool called with: "
        f"name={name}, pan={pan}, aadhaar={aadhaar}, dob={date_of_birth}"
    )

    try:
        result = verify_customer_identity(
            name=name,
            pan=pan,
            aadhaar=aadhaar,
            date_of_birth=date_of_birth
        )

        return result

    except FileNotFoundError as e:
        return {
            "verified": False,
            "customer_found": False,
            "customer_id": None,
            "checks": {
                "name_match": False,
                "dob_match": False,
                "pan_match": False,
                "aadhaar_match": False
            },
            "flags": [
                "CUSTOMER_MASTER_NOT_FOUND"
            ],
            "source": "BANK_CUSTOMER_MASTER",
            "error": str(e)
        }

    except ValueError as e:
        return {
            "verified": False,
            "customer_found": False,
            "customer_id": None,
            "checks": {
                "name_match": False,
                "dob_match": False,
                "pan_match": False,
                "aadhaar_match": False
            },
            "flags": [
                "CUSTOMER_MASTER_CONFIGURATION_ERROR"
            ],
            "source": "BANK_CUSTOMER_MASTER",
            "error": str(e)
        }

    except Exception as e:
        return {
            "verified": False,
            "customer_found": False,
            "customer_id": None,
            "checks": {
                "name_match": False,
                "dob_match": False,
                "pan_match": False,
                "aadhaar_match": False
            },
            "flags": [
                "KYC_VERIFICATION_ERROR"
            ],
            "source": "BANK_CUSTOMER_MASTER",
            "error": str(e)
        }