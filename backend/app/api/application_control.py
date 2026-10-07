from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.Database.firebase_db import get_all_applications
from app.Database.firebase_db import get_application_by_id
from pydantic import BaseModel, EmailStr
from datetime import date
from app.Database.firebase_db import save_application


router = APIRouter(
    prefix="/application_control",
    tags=["application_control"],
)

#get all applications
@router.get("/get_all_application")
async def get_applications():
    try:
        applications = get_all_applications()

        return {
            "success": True,
            "count": len(applications),
            "applications": applications
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )



#Get application by id
@router.get("/get_application_by_id/{application_id}")
async def get_application_by_id(application_id: str):
    try:
        application = get_application_by_id(application_id)

        if application is None:
            raise HTTPException(
                status_code=404,
                detail=f"Application {application_id} not found",
            )

        return {
            "success": True,
            "application": application
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )


class Address(BaseModel):
    line1: str
    city: str
    state: str
    postal_code: str
    country: str


class Customer(BaseModel):
    customer_id: str
    customer_type: str
    full_name: str
    date_of_birth: date
    pan: str
    aadhaar: str
    email: EmailStr
    phone: str
    address: Address


class LoanDetails(BaseModel):
    loan_type: str
    requested_amount: float
    tenure_months: int


class LoanApplication(BaseModel):
    workflow_status: str
    current_agent: str
    customer: Customer
    loan_details: LoanDetails

application_id: int = 100
def application_id_allocation():
    global application_id
    application_id += 1
    return application_id
     

    
@router.post("/new_loan_application")
async def new_Loan_Application(request: LoanApplication):
    try:
        loan_id = (
       "LOAN-"
        + request.loan_details.loan_type
        + "-"
        + str(application_id_allocation())
        )
        
        result = save_application(loan_id,request.model_dump(mode="json"))

        return result

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )



    