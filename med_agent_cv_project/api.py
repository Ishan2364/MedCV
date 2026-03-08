import os
import shutil
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
# Import your newly created wrapper function!
from main import run_medcv_pipeline

app = FastAPI(title="MedCV AI Backend", version="1.0")
app.mount("/data", StaticFiles(directory="data"), name="data")
# 1. CORS Setup (Crucial for React to talk to Python without being blocked)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Your Vite React URL
    allow_credentials=True,
    allow_methods=["*"],                      
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {"message": "MedCV AI Backend is actively running and connected."}

# 2. The Main Analysis Endpoint
@app.post("/api/analyze")
async def analyze_anomaly(
    patient_id: str = Form(...), 
    file: UploadFile = File(...)
):
    print(f"\n📥 [API] Received image {file.filename} for Patient ID: {patient_id}")
    
    try:
        # Step A: Securely save the uploaded image to a temporary folder
        upload_dir = "data/uploads"
        os.makedirs(upload_dir, exist_ok=True)
        
        file_path = os.path.join(upload_dir, file.filename)
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        print(f"✅ [API] Image saved temporarily at {file_path}")

        # Step B: Trigger your LangGraph AI Pipeline!
        result = run_medcv_pipeline(patient_id=patient_id, image_path=file_path)

        # Step C: Return the AI's final diagnosis back to the React frontend
        return {
            "status": "success",
            "patient_id": patient_id,
            "report": result["final_report"],
            "cv_metrics": result["cv_metrics"],
            "triage": result["triage_report"]
        }

    except Exception as e:
        print(f"❌ [API] Error during analysis: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    # Runs the server on port 8000
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)