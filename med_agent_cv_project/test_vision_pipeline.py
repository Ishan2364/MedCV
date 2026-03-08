import os
import cv2
from dotenv import load_dotenv

from cv_pipeline.preprocessor import enhance_image
from cv_pipeline.detector import detect_and_measure
from vision_layer.vlm_triage import extract_clinical_text

# Load the API key securely
load_dotenv()

def test_vision_pipeline():
    print("="*60)
    print("      MEDICAL VISION PIPELINE TEST RUN      ")
    print("="*60)
    
    os.makedirs("data/processed_images", exist_ok=True)
    
    # ⚠️ THIS IS THE ONLY LINE YOU SHOULD CHANGE TO TEST DIFFERENT IMAGES
    raw_path = "data/sample_images/p1.jpg" 
    
    if not os.path.exists(raw_path):
        print(f"\n❌ ERROR: Could not find your image at '{raw_path}'")
        return
    
    # 1. Image Preprocessing
    print(f"\n[STEP 1] Running Preprocessor on {raw_path}...")
    
    # ⚠️ THIS MUST ALWAYS BE 'enhanced.jpg'. DO NOT TOUCH THIS LINE.
    processed_path = "data/processed_images/enhanced.jpg" 
    
    enhance_image(raw_path, processed_path)
    print(f"  -> Enhanced image saved to {processed_path}")
    
    # 2. Advanced Biomarker OpenCV Detection
    print("\n[STEP 2] Running Advanced Detector...")
    cv_metrics = detect_and_measure(processed_path, raw_path)
    
    # --- PRINTING THE HARDCORE MATH METRICS ---
    print("\n  [CV BIOMARKER REPORT]")
    print("  -> STRUCTURAL & ONCOLOGY (RED):")
    print(f"     Box:         {cv_metrics.get('otsu_bbox', 'None')}")
    print(f"     Area:        {cv_metrics.get('otsu_area', 0):.2f} px^2")
    print(f"     Circularity: {cv_metrics.get('circularity', 0.0)} (1.0 = Perfect Circle)")
    
    print("\n  -> WOUND TISSUE QUANTIZATION (RYB):")
    print(f"     Granulation (Red): {cv_metrics.get('tissue_red_pct', 0)}%")
    print(f"     Slough (Yellow):   {cv_metrics.get('tissue_yellow_pct', 0)}%")
    print(f"     Necrosis (Black):  {cv_metrics.get('tissue_black_pct', 0)}%")
    
    print("\n  -> ERYTHEMA SPREAD (GREEN):")
    print(f"     Box:         {cv_metrics.get('hsv_bbox', 'None')}")
    print(f"     Area:        {cv_metrics.get('hsv_area', 0):.2f} px^2")
    
    print(f"\n  -> Annotated: {cv_metrics.get('annotated_path', 'None')}")
    
    # 3. Gemini VLM Bridge
    print("\n[STEP 3] Running Gemini VLM Triage...")
    clinical_text = extract_clinical_text(cv_metrics)
    
    print("\n" + "="*60)
    print("                  FINAL VLM REPORT                  ")
    print("="*60)
    print(clinical_text)
    print("="*60 + "\n")

if __name__ == "__main__":
    test_vision_pipeline()