import firebase_admin
from firebase_admin import credentials, firestore
import json

with open("app/Database/firebase-service-account.json", "r", encoding="utf-8") as file:
    db_cred = json.load(file)
cred = credentials.Certificate(db_cred)


firebase_admin.initialize_app(cred)

db = firestore.client()

# db = firestore.client(database_id="loan-db")

#Saving/Storeing Application in the database
def save_application(application_id, application_data):
    db.collection("applications") \
      .document(application_id) \
      .set(application_data)

    return("Application saved:", application_id)


# application = {
#     "workflow_status": "submitted",
#     "current_agent": "customer_agent",

#     "customer": {
#         "customer_id": "CUST-000921",
#         "full_name": "Rahul Sharma",
#         "email": "rahul.sharma@example.com"
#     },

#     "loan_details": {
#         "loan_type": "personal_loan",
#         "requested_amount": 750000,
#         "tenure_months": 48
#     },

#     "risk_score": 24.0,
#     "risk_level": "low"
# }


# save_application(
#     "APP-2026-000001",
#     application
# )

#Get all the applications
def get_all_applications():
    applications = []

    docs = db.collection("applications").stream()

    for doc in docs:
        application = doc.to_dict()

        # Add Firestore document ID
        application["application_id"] = doc.id

        applications.append(application)

    return applications


#Get application_data from application_id
def get_application_by_id(application_id: str):
    doc_ref = db.collection("applications").document(application_id)
    doc = doc_ref.get()

    if not doc.exists:
        return None

    application = doc.to_dict()
    application["application_id"] = doc.id

    return application


#print(get_application_by_id("APP-2026-000001"))