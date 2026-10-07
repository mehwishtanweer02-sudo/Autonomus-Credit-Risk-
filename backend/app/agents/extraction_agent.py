from app.models.models import models
from app.guardrails.guardrails import check_guardrails

llm = models(model_name="stealth/space-bunny-alpha", temperature=0,provider="openrouter")
EXTRACTION_PROMPT = """
You are a financial document extraction specialist.

Extract only information that is explicitly present
in the supplied document.

Do not calculate values.

Return JSON containing:

revenue
ebitda
net_income
total_assets
total_liabilities
total_debt
net_worth
cash
accounts_receivable

For every field provide:

value
currency
source_page
confidence

Document:

{document}
"""


def extraction_agent(state):
    # print("▶️ [Starts RUNNING] Extraction Agent")
    document_analysis = state[
        "document_analysis"
    ]

    extracted = {}

    for document in state.get(
        "documents",
        []
    ):

        if document.get("document_type") != "financial_statement":
            continue

        pages = document_analysis.get(
            document["document_id"],
            {}
        )

        result = check_guardrails(
                prompt=EXTRACTION_PROMPT.format(document=pages ),
                categories=[
                    "pii",
                    "prompt_injection",
                    "unsafe",
                    "excessive_length",
                ],
            )

        if result["detected"]:
                print(result["reason"])

        response = llm.invoke(
            EXTRACTION_PROMPT.format(
                document=pages
            )
        )
     

        extracted[
            document["document_id"]
        ] = response.content
    # print("✅ [COMPLETED] Extraction Agent")
    return {
        "extracted_data": extracted,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["extraction_agent"]
        )
    }