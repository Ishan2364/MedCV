import firebase_admin
from firebase_admin import credentials, firestore
from datetime import datetime

# 1. Connect to Firebase
if not firebase_admin._apps:
    cred = credentials.Certificate("serviceAccountKey.json")
    firebase_admin.initialize_app(cred)

db = firestore.client()

def register_new_patient(full_name: str, age: int, sex: str, 
                         is_diabetic: bool, is_immunocompromised: bool, 
                         history_of_skin_cancer: bool, on_blood_thinners: bool, 
                         allergies: list):
    """
    Creates a highly structured patient profile in Firestore.
    Firestore will automatically generate a unique Patient ID.
    """
    
    patient_data = {
        "personal_info": {
            "full_name": full_name,
            "age": age,
            "biological_sex": sex,
        },
        "clinical_profile": {
            "is_diabetic": is_diabetic,
            "is_immunocompromised": is_immunocompromised,
            "history_of_skin_cancer": history_of_skin_cancer,
            "on_blood_thinners": on_blood_thinners,
            "known_allergies": allergies
        },
        "account_metadata": {
            "created_at": datetime.now().isoformat(),
            "last_consultation": None
        }
    }
    
    # 2. CREATE AN EMPTY DOCUMENT REFERENCE
    # By not passing an ID inside document(), Firebase auto-generates a secure 20-char ID.
    new_patient_ref = db.collection("patients").document()
    
    # 3. SET THE DATA INTO THAT AUTO-GENERATED DOCUMENT
    new_patient_ref.set(patient_data)
    
    print(f"✅ Successfully registered patient: {full_name}")
    print(f"🔑 Auto-generated Patient ID: {new_patient_ref.id}")  # We can instantly access the new ID!
    print(f"📊 Clinical Profile: Diabetic={is_diabetic}, Allergies={allergies}\n")
    
    # Return the ID so your frontend can use it to log the user in
    return new_patient_ref.id

if __name__ == "__main__":
    print("🏥 Initializing MedCV Patient Registration System...\n")
    
    # Notice we no longer pass 'patient_id' here!
    id_1 = register_new_patient(
        full_name="John Doe",
        age=65,
        sex="Male",
        is_diabetic=True,               
        is_immunocompromised=False,
        history_of_skin_cancer=False,
        on_blood_thinners=True,         
        allergies=["Sulfa", "Latex"]    
    )
    
    id_2 = register_new_patient(
        full_name="Sarah Jenkins",
        age=32,
        sex="Female",
        is_diabetic=False,
        is_immunocompromised=False,
        history_of_skin_cancer=True,    
        on_blood_thinners=False,
        allergies=["None"]
    )