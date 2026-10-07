
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.guardrails.guardrails import check_guardrails as run_guardrails
from app.models.models import models



router = APIRouter(
    prefix="/guardrails",
    tags=["guardrails"],
)


llm = models(
    model_name="stealth/space-bunny-alpha",
    temperature=0,
    provider="openrouter",
)


class GuardrailRequest(BaseModel):
    prompt: str
    categories: list[str]


@router.post("/guardrails_testbed")
async def guardrails_testbed(request: GuardrailRequest):
    try:
        result = run_guardrails(
            prompt=request.prompt,
            categories=request.categories,
            llm=llm,
        )

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

