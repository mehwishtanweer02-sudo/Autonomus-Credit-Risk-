import os
import pandas as pd


# Path to the bank's customer master file
CUSTOMER_MASTER_PATH = os.getenv(
    "CUSTOMER_MASTER_PATH",
    "app/data/bank_customer_master.csv"
)


def _normalize(value):
    """
    Normalize values before comparison.

    This handles:
    - None / NaN
    - leading/trailing spaces
    - case differences
    - accidental spaces in Aadhaar/PAN
    """
    if value is None:
        return ""

    if pd.isna(value):
        return ""

    return str(value).strip().upper().replace(" ", "")


def _load_customer_master():
    """
    Load the bank customer master from CSV or Excel.
    """

    if not os.path.exists(CUSTOMER_MASTER_PATH):
        raise FileNotFoundError(
            f"Customer master file not found: {CUSTOMER_MASTER_PATH}"
        )

    file_extension = os.path.splitext(
        CUSTOMER_MASTER_PATH
    )[1].lower()

    if file_extension == ".csv":
        return pd.read_csv(CUSTOMER_MASTER_PATH, dtype=str)

    if file_extension in [".xlsx", ".xls"]:
        return pd.read_excel(
            CUSTOMER_MASTER_PATH,
            dtype=str
        )

    raise ValueError(
        "Unsupported customer master format. "
        "Use CSV or Excel (.xlsx/.xls)."
    )


def verify_customer_identity(
    name: str,
    pan: str,
    aadhaar: str,
    date_of_birth: str
) -> dict:
    """
    Verify an applicant against the bank customer master.

    PAN is used as the primary lookup key.
    Once a customer is found, name, DOB and Aadhaar
    are compared with the bank's stored information.
    """

    df = _load_customer_master()

    required_columns = {
        "customer_id",
        "full_name",
        "date_of_birth",
        "pan",
        "aadhaar"
    }

    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Customer master is missing columns: {missing_columns}"
        )

    # Normalize input values
    input_name = _normalize(name)
    input_pan = _normalize(pan)
    input_aadhaar = _normalize(aadhaar)
    input_dob = _normalize(date_of_birth)

    # ---------------------------------------------------------
    # Step 1: Find customer using PAN
    # ---------------------------------------------------------

    pan_matches = df[
        df["pan"].apply(_normalize) == input_pan
    ]

    if pan_matches.empty:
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
                "CUSTOMER_NOT_FOUND"
            ],
            "source": "BANK_CUSTOMER_MASTER"
        }

    # There should ideally be only one customer for a PAN.
    if len(pan_matches) > 1:
        return {
            "verified": False,
            "customer_found": True,
            "customer_id": None,
            "checks": {
                "name_match": False,
                "dob_match": False,
                "pan_match": True,
                "aadhaar_match": False
            },
            "flags": [
                "DUPLICATE_PAN_IN_CUSTOMER_MASTER"
            ],
            "source": "BANK_CUSTOMER_MASTER"
        }

    # Get the matching customer
    customer = pan_matches.iloc[0]

    # ---------------------------------------------------------
    # Step 2: Compare identity fields
    # ---------------------------------------------------------

    name_match = (
        input_name
        == _normalize(customer["full_name"])
    )

    dob_match = (
        input_dob
        == _normalize(customer["date_of_birth"])
    )

    pan_match = (
        input_pan
        == _normalize(customer["pan"])
    )

    aadhaar_match = (
        input_aadhaar
        == _normalize(customer["aadhaar"])
    )

    # ---------------------------------------------------------
    # Step 3: Collect mismatch flags
    # ---------------------------------------------------------

    flags = []

    if not name_match:
        flags.append("NAME_MISMATCH")

    if not dob_match:
        flags.append("DOB_MISMATCH")

    if not pan_match:
        flags.append("PAN_MISMATCH")

    if not aadhaar_match:
        flags.append("AADHAAR_MISMATCH")

    # ---------------------------------------------------------
    # Step 4: Final verification decision
    # ---------------------------------------------------------

    verified = (
        name_match
        and dob_match
        and pan_match
        and aadhaar_match
    )

    return {
        "verified": verified,
        "customer_found": True,
        "customer_id": customer["customer_id"],
        "checks": {
            "name_match": name_match,
            "dob_match": dob_match,
            "pan_match": pan_match,
            "aadhaar_match": aadhaar_match
        },
        "flags": flags,
        "source": "BANK_CUSTOMER_MASTER"
    }