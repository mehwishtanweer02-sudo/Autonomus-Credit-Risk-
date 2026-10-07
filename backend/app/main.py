from fastapi import FastAPI

from app.api.workflow_execution import router
from app.api.policy_ingest_api import router as policy_router
from fastapi.middleware.cors import CORSMiddleware
from app.api.gaurdrails_testbed import router as guardrails_testbed
from app.api.create_applications import router as create_new_application
from app.api.get_all_application import router as get_all_applications
app = FastAPI(
    title="Autonomous Credit Risk Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5174","http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# This is to start the Existing underwriting workflow API
app.include_router(router)

app.include_router(guardrails_testbed)

# policy ingestion and search API
app.include_router(policy_router)

#for new Loan application creation
app.include_router(create_new_application)

#Get all Applications
app.include_router(get_all_applications)


@app.get("/health")
def health():

    return {
        "status": "healthy"
    }