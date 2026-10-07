
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from datetime import date

from app.Database.firebase_db import save_application


router = APIRouter(
    prefix="/create_application",
    tags=["create_application"],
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
async def newLoanApplication(request: LoanApplication):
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

