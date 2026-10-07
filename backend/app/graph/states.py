from typing import TypedDict, Any, Optional


class UnderwritingState(TypedDict, total=False):

    # Workflow
    application_id: str
    workflow_status: str
    current_agent: str
    completed_agents: list[str]

    # Customer
    customer: dict[str, Any]
    customer_verification: dict[str, Any]

    # Loan
    loan_details: dict[str, Any]

    # Documents
    documents: list[dict[str, Any]]
    required_documents: list[str]
    missing_documents: list[str]
    document_analysis: dict[str, Any]

    # Extraction
    extracted_data: dict[str, Any]
    extraction_confidence: dict[str, float]

    # Financial
    financial_data: dict[str, Any]
    financial_metrics: dict[str, Any]

    # Banking
    bank_analysis: dict[str, Any]

    # Credit
    credit_report: dict[str, Any]
    credit_analysis: dict[str, Any]

    # Policy
    applicable_policies: list[dict[str, Any]]
    policy_results: list[dict[str, Any]]
    policy_exceptions: list[dict[str, Any]]

    # Risk
    risk_features: dict[str, Any]
    risk_score: Optional[float]
    risk_level: Optional[str]
    risk_factors: list[dict[str, Any]]

    # Fraud
    fraud_signals: list[dict[str, Any]]
    fraud_score: Optional[float]
    fraud_status: Optional[str]

    # Underwriting
    underwriting_analysis: dict[str, Any]
    recommendation: dict[str, Any]

    # HITL
    human_review_required: bool
    human_review_reason: list[str]
    human_decision: Optional[str]
    human_comments: Optional[str]

    # Evidence
    evidence: list[dict[str, Any]]
    citations: list[dict[str, Any]]

    # Errors
    errors: list[dict[str, Any]]
    warnings: list[str]

    # Audit
    audit_events: list[dict[str, Any]]

    # Final report
    final_report: Optional[str]