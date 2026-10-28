
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.services.caching import cached_answer



router = APIRouter(
    prefix="/caching",
    tags=["caching"],
)





class model_with_caching_Request(BaseModel):
    prompt: str
    tenant_id: str
    use_semantic: bool 


@router.post("/caching_testbed")
async def caching_testbed(request: model_with_caching_Request):
    try:
        result = cached_answer(
            query = request.prompt,
            tenant_id = request.tenant_id,
            use_semantic = request.use_semantic,
        )

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

