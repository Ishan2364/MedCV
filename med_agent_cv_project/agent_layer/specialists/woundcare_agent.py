import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage
from agent_layer.vectorless_rag import fetch_from_firebase, db

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash", 
    temperature=0.2, 
    api_key=os.getenv("GEMINI_API_KEY")
)

def wound_care_agent_node(state):
    print("🩹 [WOUND CARE AGENT] Activated. Performing Smart RAG Lookup...")
    
    # 1. Pull the FULL dictionary from Firebase, not just the text string
    doc_ref = db.collection("wound_care_kb").document("clinical_guidelines")
    kb_data = doc_ref.get().to_dict()
    
    if not kb_data:
        kb_data = {}
        
    # 2. SMART RETRIEVAL: Only pick the text we actually need based on the CV math or VLM Triage!
    relevant_guidelines = ""
    cv_math = state.get("cv_metrics", {})
    triage = state.get("triage_report", {})
    
    # Example Logic: If it's a burn, ONLY grab the burn guidelines
    if "burn" in triage.get("primary_anomaly", "").lower():
        print("-> Smart RAG: Retrieving ONLY Thermal Burn Guidelines.")
        relevant_guidelines = str(kb_data.get("thermal_and_chemical_burn_guidelines", "Standard burn care."))
        
    # Example Logic: If OpenCV says it's necrotic (Black > 50%), ONLY grab the Necrosis guidelines
    elif cv_math.get("black_pct", 0) > 50 or "necrosis" in triage.get("primary_anomaly", "").lower():
        print("-> Smart RAG: Retrieving ONLY Necrotic Tissue Guidelines.")
        relevant_guidelines = str(kb_data.get("necrotic_tissue_management_black", "Standard necrosis care."))
        
    else:
        # Fallback to general overview if no specific threshold is hit
        print("-> Smart RAG: Retrieving General Overview.")
        relevant_guidelines = str(kb_data.get("clinical_overview", "Standard wound care."))
    
    # ALWAYS grab the absolute contraindications (Safety first!)
    safety_rules = str(kb_data.get("absolute_contraindications", ""))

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