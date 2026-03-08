import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase only once
if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()

def fetch_from_firebase(collection_name: str, document_name: str) -> str:
    """Helper function to pull the massive clinical JSONs from Firebase."""
    doc_ref = db.collection(collection_name).document(document_name)
    doc = doc_ref.get()
    if doc.exists:
        return doc.to_dict().get("full_protocol_text", "No protocol found.")
    return "Standard medical guidelines apply. Document missing in database."

def fetch_patient_profile(patient_id: str) -> dict:
    """Fetches the user's profile from the 'patients' collection using their ID."""
    doc_ref = db.collection("patients").document(patient_id)
    doc = doc_ref.get()
    
    if doc.exists:
        return doc.to_dict()
    else:
        print(f"⚠️ Warning: No patient profile found for ID: {patient_id}")
        return {}