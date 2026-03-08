import os
import json
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from agent_layer.vectorless_rag import db

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", 
    temperature=0.2, 
    api_key=os.getenv("GEMINI_API_KEY")
)

def pathology_agent_node(state):
    print("🔬 [PATHOLOGY AGENT] Activated. Performing Smart RAG Lookup...")
    
    doc_ref = db.collection("pathology_kb").document("clinical_guidelines")
    kb_data = doc_ref.get().to_dict() or {}
        
    relevant_guidelines = ""
    triage = state.get("triage_report", {})
    anomaly = str(triage.get("primary_anomaly", "")).lower()
    
    # 2. SMART RETRIEVAL
    if "psoriasis" in anomaly:
        print("-> Smart RAG: Retrieving Psoriasis Guidelines.")
        relevant_guidelines = json.dumps(kb_data.get("psoriasis_management_guidelines", {}))
    elif "eczema" in anomaly or "atopic" in anomaly or "dermatitis" in anomaly:
        print("-> Smart RAG: Retrieving Eczema/Atopic Dermatitis Guidelines.")
        relevant_guidelines = json.dumps(kb_data.get("atopic_dermatitis_eczema_guidelines", {}))
    elif "infect" in anomaly or "cellulitis" in anomaly or "tinea" in anomaly:
        print("-> Smart RAG: Retrieving Cutaneous Infection Guidelines.")
        relevant_guidelines = json.dumps(kb_data.get("cutaneous_infections_guidelines", {}))
    else:
        print("-> Smart RAG: Retrieving General Pathology Overview.")
        relevant_guidelines = str(kb_data.get("clinical_overview", "Standard pathology care."))
    
    safety_rules = json.dumps(kb_data.get("absolute_contraindications", []))

    clinical_profile = state.get("patient_profile", {}).get("clinical_profile", "No medical history provided.")

    prompt = f"""
    You are the Lead Medical Specialist for this case. 
    
    SPECIFIC RAG GUIDELINES FOR THIS CASE:
    {relevant_guidelines}
    
    SAFETY RULES (DO NOT VIOLATE):
    {safety_rules}
    
    PATIENT'S EXISTING MEDICAL HISTORY:
    {clinical_profile}
    
    PATIENT CASE (CV & VLM Output):
    {state['case_summary']}
    
    Based strictly on the Guidelines, Safety Rules, and the PATIENT'S EXISTING MEDICAL HISTORY, format your response EXACTLY with these three markdown headings:
    
    ### 1. Diagnosis
    [Provide the specific medical condition based on CV math]
    
    ### 2. Possible Precautions
    [Explicitly address any risks related to their specific medical history (e.g., if they are diabetic or on blood thinners) and list contraindications]
    
    ### 3. Treatment Steps
    [Provide a highly specific, step-by-step clinical/surgical protocol. Adjust the treatment if they have relevant allergies or conditions.]
    """
    
    response = llm.invoke([HumanMessage(content=prompt)])
    return {"final_report": response.content}