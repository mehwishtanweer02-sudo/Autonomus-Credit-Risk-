from ..tools.document_tool import extract_pdf_text


REQUIRED_DOCUMENTS = [
    "identity",
    "financial_statement",
    "bank_statement",
    "tax_return"
]


def document_agent(state):
    # print("▶️ [Starts RUNNING] Document Agent")
    
    documents = state.get(
        "documents",
        []
    )

    processed = []

    document_types = {
        doc.get("document_type")
        for doc in documents
    }

    missing = [
        doc
        for doc in REQUIRED_DOCUMENTS
        if doc not in document_types
    ]

    for document in documents:

        result = extract_pdf_text.invoke({
            "file_path": document["storage_url"]
        })

        processed.append({
            "document_id": document["document_id"],
            "document_type": document["document_type"],
            "page_count": result["page_count"],
            "pages": result["pages"]
        })
    # print("✅ [COMPLETED] Document Agent")
    return {
        "document_analysis": {
            "processed": processed
        },
        "missing_documents": missing,
        "completed_agents": (
            state.get("completed_agents", [])
            + ["document_agent"]
        )
    }