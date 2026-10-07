from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel, Field

from ..services.document_ingest import (
    ingest_policy_document,
    search_policy_documents,
)

router = APIRouter(prefix="/policies", tags=["Policies"])


@router.post("/upload")
async def upload_policy(
    file: UploadFile = File(...),
    document_id: str = Form(...),
    document_type: str = Form("policy"),
):
    try:
        content = await file.read()

        result = ingest_policy_document(
            filename=file.filename or "policy.pdf",
            content=content,
            document_id=document_id,
            document_type=document_type,
        )

        return result

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


class PolicySearchRequest(BaseModel):
    query: str
    top_k: int = Field(default=5, ge=1, le=50)


@router.post("/search")
def search_policies(request: PolicySearchRequest):
    results = search_policy_documents(
        query=request.query,
        top_k=request.top_k,
    )

    return {"results": results}