import os
from langgraph.graph import StateGraph, END

# Import the State and Supervisor Nodes
from agent_layer.Supervisor import (
    PatientState, 
    intake_and_cv_node, 
    vlm_triage_node, 
    supervisor_router
)

# Import the Specialist Nodes
from agent_layer.specialists.oncology_agent import oncology_agent_node
from agent_layer.specialists.woundcare_agent import wound_care_agent_node
from agent_layer.specialists.pathology_agent import pathology_agent_node

# ==========================================
# BUILD THE LANGGRAPH
# ==========================================
workflow = StateGraph(PatientState)

# Add Nodes
workflow.add_node("intake_cv", intake_and_cv_node)
workflow.add_node("triage", vlm_triage_node)
workflow.add_node("oncology_agent", oncology_agent_node)
workflow.add_node("woundcare_agent", wound_care_agent_node)
workflow.add_node("pathology_agent", pathology_agent_node)

# Add Edges (Flow)
workflow.set_entry_point("intake_cv")
workflow.add_edge("intake_cv", "triage")

# Add Conditional Routing
workflow.add_conditional_edges(
    "triage",
    supervisor_router,
    {
        "oncology_agent": "oncology_agent",
        "woundcare_agent": "woundcare_agent",
        "pathology_agent": "pathology_agent",
        END: END  # 👈 THE FIX: Maps the actual LangGraph END object!
    }
)

# Route specialists to END
workflow.add_edge("oncology_agent", END)
workflow.add_edge("woundcare_agent", END)
workflow.add_edge("pathology_agent", END)

# Compile the Graph
medcv_app = workflow.compile()

# ==========================================
# NEW: WRAPPER FUNCTION FOR THE FASTAPI
# ==========================================
def run_medcv_pipeline(patient_id: str, image_path: str):
    print(f"\n🚀 Starting MedCV LangGraph System for Patient: {patient_id}...\n")
    
    # 1. Setup initial input state
    input_state = {
        "thread_id": patient_id,
        "raw_image_path": image_path
    }
    
    # 2. Run the graph
    final_state = medcv_app.invoke(input_state)
    
    # 3. Print out the logs to the terminal (so you can still watch it work!)
    print("\n" + "="*60)
    print("🏥 FINAL SPECIALIST REPORT GENERATED")
    print("="*60)
    print(final_state.get("final_report", "No report generated."))
    
    # 4. Return the structured data back to the API
    return {
        "cv_metrics": final_state.get("cv_metrics", {}),
        "triage_report": final_state.get("triage_report", {}),
        "final_report": final_state.get("final_report", "No report generated.")
    }

# ==========================================
# KEEP LOCAL TESTING ABILITY
# ==========================================
if __name__ == "__main__":
    # If you run `python main.py` directly, it will test locally like before
    test_result = run_medcv_pipeline(
        patient_id="patient_001_melanoma",
        image_path="data/sample_images/B2.jpg"
    )