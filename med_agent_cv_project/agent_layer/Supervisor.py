import json
from typing import TypedDict, Dict, Any
from langgraph.graph import END
import os
from dotenv import load_dotenv
load_dotenv()  

# ⚠️ BRINGING BACK YOUR REAL IMPORTS
from cv_pipeline.preprocessor import enhance_image
from cv_pipeline.detector import detect_and_measure
from vision_layer.vlm_triage import extract_clinical_text
from agent_layer.vectorless_rag import fetch_patient_profile

# ==========================================
# 1. Define the Global Patient State
# ==========================================
class PatientState(TypedDict):
    """
    The 'Shared Brain' of the Supervisor.
    We minimize tokens by storing structured data, not just raw chat.
    """
    thread_id: str                
    raw_image_path: str
    patient_profile: Dict[str, Any]
    cv_metrics: Dict[str, Any]    
    triage_report: Dict[str, Any] 
    case_summary: str             
    last_agent_response: str      # Restored from your detailed code
    user_question: str            # Restored from your detailed code
    final_report: str             # Added for the Specialist Agents to write to

# ==========================================
# 2. Supervisor Task: Intake & CV Analysis
# ==========================================
def intake_and_cv_node(state: PatientState):
    print(f"\n[SUPERVISOR] Starting Intake for Patient ID: {state['thread_id']}...")
    
    # 1. FETCH THE PATIENT'S MEDICAL HISTORY FIRST
    profile_data = fetch_patient_profile(state["thread_id"])
    print(f"[SUPERVISOR] Loaded Profile: {profile_data.get('personal_info', {}).get('full_name', 'Unknown')}")
    
    if not state.get("raw_image_path"):
        print("[SUPERVISOR] No new image detected. Skipping CV analysis.")
        return {"patient_profile": profile_data}

    print(f"[SUPERVISOR] Analyzing new image...")
    processed_path = "data/processed_images/enhanced.jpg"
    enhance_image(state["raw_image_path"], processed_path)
    
    metrics = detect_and_measure(processed_path, state["raw_image_path"])
    
    # Return both the CV math AND the patient profile!
    return {
        "cv_metrics": metrics,
        "patient_profile": profile_data
    }

# ==========================================
# 3. Supervisor Task: VLM Triage & Case Summary
# ==========================================
def vlm_triage_node(state: PatientState):
    """
    TASK: Translate math into medicine using Gemini and update the Case Summary.
    """
    if not state.get("cv_metrics"):
        return state

    print("[SUPERVISOR] Running real VLM Triage...")
    
    json_response = extract_clinical_text(state["cv_metrics"])
    
    try:
        clean_json = json_response.replace('```json', '').replace('```', '').strip()
        triage_data = json.loads(clean_json)
        
        # TOKEN OPTIMIZATION: Create a concise summary of the findings 
        new_summary = f"Diagnosis: {triage_data.get('primary_anomaly')}. " \
                      f"Severity: {triage_data.get('severity_level')}. " \
                      f"Key Metrics: {state['cv_metrics'].get('circularity', 'N/A')} circ."
        
        return {
            "triage_report": triage_data,
            "case_summary": new_summary
        }
    except Exception as e:
        print(f"❌ Supervisor JSON Error: {e}")
        # 🛡️ THE FIX: Return a safe fallback instead of crashing the pipeline
        return {
            "triage_report": {
                "primary_anomaly": "Unidentified Anomaly", 
                "severity_level": "Unknown", 
                "recommended_specialist_routing": "pathology_agent"
            },
            "case_summary": "VLM extraction failed. Defaulting to general pathology review."
        }

# ==========================================
# 4. Supervisor Task: Intelligent Routing
# ==========================================
def supervisor_router(state: PatientState):
    """
    TASK: Decision Gatekeeper. Directs flow to the correct specialist.
    """
    if state.get("user_question") and state.get("triage_report"):
        print(f"[SUPERVISOR] Handling follow-up for: {state['triage_report'].get('primary_anomaly')}")
    
    # 🛡️ THE FIX: Make it case-insensitive and handle empty strings safely
    triage_data = state.get("triage_report", {})
    routing = str(triage_data.get("recommended_specialist_routing", "")).lower()
    
    print(f"[ROUTER] VLM requested routing to: '{routing}'")
    
    # Route to the names defined in main.py using safe substring matching
    if "oncology" in routing or "cancer" in routing or "melanoma" in routing: 
        return "oncology_agent"
    elif "wound" in routing or "burn" in routing or "ulcer" in routing: 
        return "woundcare_agent"
    elif "pathology" in routing or "dermatitis" in routing or "psoriasis" in routing: 
        return "pathology_agent"
    else:
        # 🛡️ THE FIX: Never return END here. Always default to Pathology so the UI gets a report.
        print("⚠️ [ROUTER WARNING] Unrecognized or empty routing. Defaulting to Pathology Agent.")
        return "pathology_agent"