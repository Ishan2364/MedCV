import os
from datetime import datetime
from dotenv import load_dotenv

# Import Firebase connection and your LangGraph app!
from agent_layer.vectorless_rag import db
from main import medcv_app

# Load environment variables
load_dotenv()

def create_high_risk_test_patient():
    """Step 1: Create a brand new patient with specific medical risks."""
    print("🏥 [SYSTEM] Registering new high-risk patient in MedCV Database...")
    
    patient_data = {
        "personal_info": {
            "full_name": "Marcus Vance (Simulated)",
            "age": 72,
            "biological_sex": "Male",
        },
        "clinical_profile": {
            "is_diabetic": True,               # High risk for wound healing
            "is_immunocompromised": False,
            "history_of_skin_cancer": False,
            "on_blood_thinners": True,         # High risk for surgical bleeding!
            "known_allergies": ["Silver Sulfadiazine", "Latex"] # Crucial: AI must not prescribe Silver!
        },
        "account_metadata": {
            "created_at": datetime.now().isoformat()
        }
    }
    
    # Auto-generate a unique ID
    new_patient_ref = db.collection("patients").document()
    new_patient_ref.set(patient_data)
    
    print(f"✅ Patient Created! ID: {new_patient_ref.id}")
    return new_patient_ref.id

def save_consultation_record(patient_id, final_state):
    """Step 3: Save the AI's final report and image path back to the patient's profile."""
    print(f"\n💾 [SYSTEM] Saving consultation record to EHR for Patient: {patient_id}...")
    
    # Safely extract CV metrics (Converting any weird OpenCV types to strings/standard floats)
    raw_metrics = final_state.get("cv_metrics", {})
    safe_metrics = {str(k): str(v) for k, v in raw_metrics.items()}
    
    consultation_data = {
        "timestamp": datetime.now().isoformat(),
        "raw_image_input": str(final_state.get("raw_image_path", "")),
        "annotated_anomaly_image": "data/processed_images/annotated_anomaly.jpg",
        "cv_metrics_recorded": safe_metrics,  # 👈 Now 100% Firebase safe!
        "vlm_diagnosis": str(final_state.get("triage_report", {}).get("primary_anomaly", "Unknown")),
        "specialist_report": str(final_state.get("final_report", "No report generated."))
    }
    
    try:
        # Save it in a sub-collection named 'consultation_history' inside the patient's document
        history_ref = db.collection("patients").document(patient_id).collection("consultation_history").document()
        history_ref.set(consultation_data)
        
        print(f"✅ Consultation securely saved to Firebase! Record ID: {history_ref.id}")
    except Exception as e:
        print(f"\n❌ CRITICAL ERROR saving to Firebase: {e}")

if __name__ == "__main__":
    print("=======================================================")
    print(" 🚀 INITIATING MEDCV FULL PIPELINE SIMULATION")
    print("=======================================================\n")
    
    # 1. CREATE THE PATIENT
    new_patient_id = create_high_risk_test_patient()
    
    # 2. RUN THE LANGGRAPH PIPELINE
    print("\n⚙️ [SYSTEM] Launching LangGraph AI Pipeline...")
    test_input = {
        "thread_id": new_patient_id,  # Passing our brand new patient ID!
        "raw_image_path": "data/sample_images/B2.jpg"
    }
    
    # Execute the graph
    final_state = medcv_app.invoke(test_input)
    
    # 3. SAVE THE RESULTS TO THE DATABASE
    save_consultation_record(new_patient_id, final_state)
    
    # 4. PRINT THE FINAL OUTPUT FOR YOU TO SEE
    print("\n" + "="*60)
    print("🏥 FINAL CLINICAL REPORT GENERATED:")
    print("="*60)
    print(final_state.get("final_report"))
    print("="*60)