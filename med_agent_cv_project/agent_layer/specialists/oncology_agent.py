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

def oncology_agent_node(state):
    print("🩺 [ONCOLOGY AGENT] Activated. Performing Smart RAG Lookup...")
    
    # 1. Pull the raw JSON structure from Firebase
    doc_ref = db.collection("oncology_kb").document("clinical_guidelines")
    kb_data = doc_ref.get().to_dict() or {}
        
    # 2. SMART RETRIEVAL: Filter based on VLM Triage
    relevant_guidelines = ""
    triage = state.get("triage_report", {})
    anomaly = str(triage.get("primary_anomaly", "")).lower()
    
    if "melanoma" in anomaly:
        print("-> Smart RAG: Retrieving ONLY Melanoma Guidelines.")
        relevant_guidelines = json.dumps(kb_data.get("melanoma_guidelines", {}))
    elif "basal" in anomaly or "bcc" in anomaly:
        print("-> Smart RAG: Retrieving ONLY BCC Guidelines.")
        relevant_guidelines = json.dumps(kb_data.get("basal_cell_carcinoma_guidelines", {}))
    elif "squamous" in anomaly or "scc" in anomaly:
        print("-> Smart RAG: Retrieving ONLY SCC Guidelines.")
        relevant_guidelines = json.dumps(kb_data.get("squamous_cell_carcinoma_guidelines", {}))
    else:
        print("-> Smart RAG: Retrieving General Oncology Overview.")
        relevant_guidelines = str(kb_data.get("clinical_overview", "Standard oncology care."))
    
    # ALWAYS pull contraindications and emergency rules
    safety_rules = json.dumps(kb_data.get("absolute_contraindications", []))
    emergencies = json.dumps(kb_data.get("emergency_triggers", {}))

    # 3. Build a targeted, token-efficient prompt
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
    
    